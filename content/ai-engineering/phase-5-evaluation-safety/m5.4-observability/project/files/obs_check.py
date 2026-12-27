"""Check your redacted export and your findings.

    python obs_check.py          # run in the folder with traces.jsonl, redacted_export.jsonl and findings.json

It recomputes the daily metrics from traces.jsonl, compares the export with the original span by span, and
checks each reported incident against what really happened that week. Results go to check_report.json.
"""
import json
import math
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path.cwd()
sys.path.insert(0, str(HERE))
from make_traces import hidden_truth  # noqa: E402

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
ORDER = re.compile(r"K-\d{5}")
SIGNALS = {"cost_per_trace": "cost_per_trace", "error_rate": "error_rate", "latency_p95": "error_rate",
           "thumbs_down_rate": "thumbs_down_rate", "empty_retrieval_rate": "thumbs_down_rate"}
checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def finish():
    (HERE / "check_report.json").write_text(json.dumps(checks, indent=2) + "\n")
    bad = sum(not c["ok"] for c in checks)
    print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
    sys.exit(1 if bad else 0)


def jsonl(name):
    with open(HERE / name) as f:
        return [json.loads(line) for line in f]


def texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from texts(v)
    elif isinstance(value, list):
        for v in value:
            yield from texts(v)


def numbers(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from numbers(v, f"{path}.{k}")
    elif isinstance(value, (int, float, bool)) or value is None:
        yield path, value


def hour_of(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:00")


def expected_daily(spans):
    roots = [s for s in spans if s["parent_id"] is None]
    cost = defaultdict(float)
    for s in spans:
        if s["kind"] == "llm":
            cost[s["trace_id"]] += s["attrs"]["cost_usd"]
    by_day = defaultdict(list)
    for r in roots:
        by_day[hour_of(r["start_ms"])[:10]].append(r)
    out = {}
    for day, rs in by_day.items():
        lat = sorted(r["end_ms"] - r["start_ms"] for r in rs)
        votes = [r["attrs"]["feedback"] for r in rs if r["attrs"]["feedback"]]
        out[day] = {"traces": len(rs), "p95_latency_ms": lat[math.ceil(0.95 * len(lat)) - 1],
                    "error_rate": sum(r["attrs"]["status"] == "error" for r in rs) / len(rs),
                    "cost_per_trace_usd": sum(cost[r["trace_id"]] for r in rs) / len(rs),
                    "thumbs_down_rate": votes.count("down") / len(votes)}
    return out


def affected(spans):
    """Trace ids that each planted incident really hit."""
    hit = {"prompt_version": set(), "tool": set(), "index": set()}
    for s in spans:
        a = s["attrs"]
        if s["parent_id"] is None and a.get("prompt_version") == "v7":
            hit["prompt_version"].add(s["trace_id"])
        if s["kind"] == "tool" and a["tool"] == "order_lookup" and a["status"] == "timeout":
            hit["tool"].add(s["trace_id"])
        if s["kind"] == "retrieval" and a["index"] == "kb-2027-01" and a["n_results"] == 0:
            hit["index"].add(s["trace_id"])
    return hit


def main():
    for name in ("traces.jsonl", "redacted_export.jsonl", "findings.json"):
        if not (HERE / name).exists():
            sys.exit(f"{name} not found: run make_traces.py and your analysis first")
    spans = jsonl("traces.jsonl")

    # Redaction
    export = jsonl("redacted_export.jsonl")
    check("the export has one line per span, in the same order",
          [s.get("span_id") for s in export] == [s["span_id"] for s in spans], f"{len(export)} lines vs {len(spans)} spans")
    leaks = [s.get("span_id") for s in export if any(EMAIL.search(t) or PHONE.search(t) for t in texts(s))]
    check("no phone numbers or emails left in the export", not leaks, f"{len(leaks)} spans, e.g. {leaks[:3]}")
    orders_in = sum(len(ORDER.findall(t)) for s in spans for t in texts(s))
    orders_out = sum(len(ORDER.findall(t)) for s in export for t in texts(s))
    check("order ids survive redaction", orders_in == orders_out, f"{orders_out} of {orders_in} kept")
    same_numbers = all(dict(numbers(a)) == dict(numbers(b)) for a, b in zip(spans, export))
    check("ids, times, numbers and flags are unchanged", same_numbers and len(export) == len(spans))

    # Daily metrics
    try:
        findings = json.loads((HERE / "findings.json").read_text())
    except Exception as e:  # noqa: BLE001
        check("findings.json is readable JSON", False, str(e))
        return finish()
    want, got = expected_daily(spans), findings.get("daily", {})
    wrong = []
    for day, metrics in want.items():
        for k, v in metrics.items():
            g = got.get(day, {}).get(k)
            if not isinstance(g, (int, float)) or abs(g - v) > max(1e-4, 0.01 * abs(v)):
                wrong.append(f"{day} {k}")
    check("daily metrics match (traces, p95 latency, error rate, cost per trace, thumbs-down rate)", not wrong,
          f"{len(wrong)} wrong, e.g. {wrong[:3]}")

    # Incidents
    reported = findings.get("incidents", [])
    hit = affected(spans)
    truth = hidden_truth()

    def matches(inc, t):
        try:
            start = datetime.strptime(inc["start"], "%Y-%m-%dT%H:%M")
        except (KeyError, TypeError, ValueError):
            return False
        true_start = datetime.strptime(t["start"], "%Y-%m-%dT%H:%M")
        return (inc.get("cause") == t["cause"] and SIGNALS.get(inc.get("signal")) == t["signal"]
                and abs(start - true_start) <= timedelta(hours=3))

    for t in truth:
        found = [i for i in reported if matches(i, t)]
        key = next(iter(t["cause"]))
        ok = bool(found)
        detail = "no incident with this cause, signal and a start within 3 hours"
        if found:
            examples = found[0].get("example_traces") or []
            ok = len(examples) >= 3 and set(examples) <= hit[key]
            detail = "need at least 3 example traces, all actually hit by it"
        check(f"incident found: {t['name']} ({key} {t['cause'][key]})", ok, detail)
    false = [i.get("cause") for i in reported if not any(matches(i, t) for t in truth)]
    check("every reported incident is real", not false, f"not real or badly timed: {false}")
    finish()


if __name__ == "__main__":
    main()

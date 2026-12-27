"""Reference analysis of a week of support-assistant traces.

    python analyze.py          # reads traces.jsonl, writes redacted_export.jsonl and findings.json

1. Redact emails and phone numbers from every text attribute, keeping everything else (order ids included).
2. Daily metrics from the root spans and their children.
3. Incidents: for each dimension (prompt version, tool, retrieval index) and hour, compare a signal with the
   baseline from the first two days, and report a value that stays over its threshold for two hours running.
"""
import json
import math
import re
from collections import defaultdict
from datetime import datetime, timezone

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"\+?\d[\d\s-]{8,}\d")
BASELINE_HOURS = 48


def redact(value):
    if isinstance(value, str):
        return PHONE.sub("[PHONE]", EMAIL.sub("[EMAIL]", value))
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


def hour_of(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:00")


def p95(values):
    values = sorted(values)
    return values[math.ceil(0.95 * len(values)) - 1]


def load():
    with open("traces.jsonl") as f:
        return [json.loads(line) for line in f]


def daily_metrics(spans):
    roots = [s for s in spans if s["parent_id"] is None]
    cost = defaultdict(float)
    for s in spans:
        if s["kind"] == "llm":
            cost[s["trace_id"]] += s["attrs"]["cost_usd"]
    by_day = defaultdict(list)
    for r in roots:
        by_day[hour_of(r["start_ms"])[:10]].append(r)
    out = {}
    for day, rs in sorted(by_day.items()):
        votes = [r["attrs"]["feedback"] for r in rs if r["attrs"]["feedback"]]
        out[day] = {
            "traces": len(rs),
            "p95_latency_ms": p95([r["end_ms"] - r["start_ms"] for r in rs]),
            "error_rate": round(sum(r["attrs"]["status"] == "error" for r in rs) / len(rs), 4),
            "cost_per_trace_usd": round(sum(cost[r["trace_id"]] for r in rs) / len(rs), 6),
            "thumbs_down_rate": round(votes.count("down") / len(votes), 4),
        }
    return out


def sustained(hourly, threshold, min_n):
    """First hour of the first run of two consecutive hours over threshold (with enough data), or None."""
    hours = sorted(hourly)
    for a, b in zip(hours, hours[1:]):
        if all(hourly[h][1] >= min_n and hourly[h][0] / hourly[h][1] > threshold for h in (a, b)):
            return a
    return None


def find_incidents(spans):
    roots = {s["trace_id"]: s for s in spans if s["parent_id"] is None}
    t0 = min(r["start_ms"] for r in roots.values())
    early = lambda ms: ms < t0 + BASELINE_HOURS * 3600 * 1000  # noqa: E731
    incidents = []

    # Cost per trace by prompt version.
    cost = defaultdict(float)
    for s in spans:
        if s["kind"] == "llm":
            cost[s["trace_id"]] += s["attrs"]["cost_usd"]
    base = [cost[t] for t, r in roots.items() if early(r["start_ms"])]
    base_cost = sum(base) / len(base)
    hourly = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))
    for t, r in roots.items():
        cell = hourly[r["attrs"]["prompt_version"]][hour_of(r["start_ms"])]
        cell[0] += cost[t]
        cell[1] += 1
    for version, h in hourly.items():
        start = sustained(h, 2 * base_cost, 1)
        if start:
            ids = [t for t, r in roots.items() if r["attrs"]["prompt_version"] == version and hour_of(r["start_ms"]) >= start]
            incidents.append({"signal": "cost_per_trace", "cause": {"prompt_version": version}, "start": start,
                              "example_traces": sorted(ids)[:5]})

    # Error rate by tool.
    hourly = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for s in spans:
        if s["kind"] == "tool":
            cell = hourly[s["attrs"]["tool"]][hour_of(s["start_ms"])]
            cell[0] += s["attrs"]["status"] != "ok"
            cell[1] += 1
    for tool, h in hourly.items():
        start = sustained(h, 0.2, 3)
        if start:
            ids = [s["trace_id"] for s in spans if s["kind"] == "tool" and s["attrs"]["tool"] == tool
                   and s["attrs"]["status"] != "ok" and hour_of(s["start_ms"]) >= start]
            incidents.append({"signal": "error_rate", "cause": {"tool": tool}, "start": start, "example_traces": sorted(ids)[:5]})

    # Empty retrieval rate by index.
    hourly = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for s in spans:
        if s["kind"] == "retrieval":
            cell = hourly[s["attrs"]["index"]][hour_of(s["start_ms"])]
            cell[0] += s["attrs"]["n_results"] == 0
            cell[1] += 1
    for index, h in hourly.items():
        start = sustained(h, 0.15, 2)
        if start:
            ids = [s["trace_id"] for s in spans if s["kind"] == "retrieval" and s["attrs"]["index"] == index
                   and s["attrs"]["n_results"] == 0 and hour_of(s["start_ms"]) >= start]
            incidents.append({"signal": "empty_retrieval_rate", "cause": {"index": index}, "start": start,
                              "example_traces": sorted(ids)[:5]})
    return incidents


def main():
    spans = load()
    with open("redacted_export.jsonl", "w") as f:
        for s in spans:
            f.write(json.dumps(redact(s)) + "\n")
    findings = {"daily": daily_metrics(spans), "incidents": find_incidents(spans)}
    with open("findings.json", "w") as f:
        json.dump(findings, f, indent=2)
    for day, m in findings["daily"].items():
        print(day, m)
    for i in findings["incidents"]:
        print("INCIDENT", i["start"], i["signal"], i["cause"], i["example_traces"][:3])


if __name__ == "__main__":
    main()

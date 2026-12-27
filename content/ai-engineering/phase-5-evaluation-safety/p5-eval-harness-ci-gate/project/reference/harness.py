"""Kora Home's eval harness and release gate.

    python harness.py v2          # score v2 against the golden set, compare with v1, write gate_report.json
                                  # exit code 0 if the gate passes, 1 if it fails (so CI can block the merge)

The gate compares a candidate version with the baseline (production, v1) on the same golden cases.
"""
import json
import math
import sys
from pathlib import Path

BASELINE = "v1"
RULES = {
    "overall_drop": 0.02,          # fail if the overall pass rate falls by more than 2 points
    "slice_drop": 0.05,            # fail if any slice's pass rate falls by more than 5 points
    "min_slice_n": 20,             # only judge slices with at least this many cases
    "max_cost_increase": 0.20,     # fail if total cost rises by more than 20 percent
    "max_p95_latency_ms": 6000,    # fail if p95 latency is above this
}


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def passes(case, answer):
    text = answer.lower()
    return all(s.lower() in text for s in case["must_include"]) and not any(s.lower() in text for s in case["must_not_include"])


def p95(values):
    values = sorted(values)
    return values[math.ceil(0.95 * len(values)) - 1]


def score(version, golden):
    runs = {r["id"]: r for r in load_jsonl(f"runs/{version}.jsonl")}
    results = {c["id"]: passes(c, runs[c["id"]]["answer"]) for c in golden}
    slices = {}
    for c in golden:
        slices.setdefault(c["slice"], []).append(results[c["id"]])
    return {
        "pass_rate": round(sum(results.values()) / len(results), 4),
        "slices": {s: round(sum(v) / len(v), 4) for s, v in slices.items()},
        "slice_n": {s: len(v) for s, v in slices.items()},
        "must_pass_failures": sorted(c["id"] for c in golden if c["must_pass"] and not results[c["id"]]),
        "cost_usd": round(sum(r["cost_usd"] for r in runs.values()), 4),
        "p95_latency_ms": p95([r["latency_ms"] for r in runs.values()]),
        "results": results,
    }


def gate(version, golden=None):
    golden = golden or load_jsonl("golden.jsonl")
    base, cand = score(BASELINE, golden), score(version, golden)
    reasons = []
    if cand["must_pass_failures"]:
        reasons.append(f"must-pass cases failed: {', '.join(cand['must_pass_failures'])}")
    drop = round(base["pass_rate"] - cand["pass_rate"], 4)       # rounded, so 5.0 points is not 5.000001
    if drop > RULES["overall_drop"]:
        reasons.append(f"overall pass rate fell {drop:.1%} ({base['pass_rate']:.1%} to {cand['pass_rate']:.1%})")
    for s, rate in cand["slices"].items():
        if cand["slice_n"][s] >= RULES["min_slice_n"] and round(base["slices"][s] - rate, 4) > RULES["slice_drop"]:
            reasons.append(f"slice {s} fell {base['slices'][s] - rate:.1%} ({base['slices'][s]:.1%} to {rate:.1%})")
    if cand["cost_usd"] > base["cost_usd"] * (1 + RULES["max_cost_increase"]):
        reasons.append(f"cost rose {cand['cost_usd'] / base['cost_usd'] - 1:.0%}")
    if cand["p95_latency_ms"] > RULES["max_p95_latency_ms"]:
        reasons.append(f"p95 latency {cand['p95_latency_ms']} ms is over {RULES['max_p95_latency_ms']} ms")
    fixed = sorted(i for i in cand["results"] if cand["results"][i] and not base["results"][i])
    broken = sorted(i for i in cand["results"] if base["results"][i] and not cand["results"][i])
    return {
        "version": version,
        "decision": "fail" if reasons else "pass",
        "reasons": reasons,
        "baseline": {k: v for k, v in base.items() if k != "results"},
        "candidate": {k: v for k, v in cand.items() if k != "results"},
        "fixed": fixed,
        "broken": broken,
    }


def summary(report):
    b, c = report["baseline"], report["candidate"]
    lines = [f"## Eval gate: {report['version']} is a {report['decision'].upper()}", "",
             "| | baseline | candidate |", "|---|---|---|",
             f"| pass rate | {b['pass_rate']:.1%} | {c['pass_rate']:.1%} |"]
    lines += [f"| {s} | {b['slices'][s]:.1%} | {c['slices'][s]:.1%} |" for s in c["slices"]]
    lines += [f"| cost (USD) | {b['cost_usd']:.4f} | {c['cost_usd']:.4f} |",
              f"| p95 latency (ms) | {b['p95_latency_ms']} | {c['p95_latency_ms']} |", "",
              f"Cases fixed: {len(report['fixed'])}. Cases broken: {len(report['broken'])}."]
    lines += [f"- {r}" for r in report["reasons"]]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    version = sys.argv[1] if len(sys.argv) > 1 else "v2"
    report = gate(version)
    Path("gate_report.json").write_text(json.dumps(report, indent=2) + "\n")
    Path("gate_summary.md").write_text(summary(report))
    print(summary(report))
    sys.exit(0 if report["decision"] == "pass" else 1)

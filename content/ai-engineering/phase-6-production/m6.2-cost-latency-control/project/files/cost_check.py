"""Check config.json against the week's traffic: cheaper, no slower, and no worse for customers.

Usage: python cost_check.py [config.json]      (standard library only; needs workload.py beside it)
Every check prints PASS or FAIL. The numbers go to cost_report.json.
"""
import json
import sys

import workload as w

COST_TARGET = 0.35      # at most 35% of the baseline bill
OVERALL_DROP = 1.0      # quality may fall by at most 1 point overall
ROUTE_DROP = 2.0        # and by at most 2 points on any route
SLOWEST = 20.0          # no customer waits longer than this, in seconds

path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
bad = 0


def check(name, ok, detail=""):
    global bad
    bad += not ok
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def valid(config):
    problems = []
    for route in w.ROUTES:
        rc = config.get("routes", {}).get(route)
        if not isinstance(rc, dict):
            problems.append(f"{route}: missing")
            continue
        if rc.get("model") not in ("small", "large", "cascade"):
            problems.append(f"{route}: model must be small, large or cascade")
        for field, lo, hi in (("top_k", 0, 10), ("history_turns", 0, 20), ("max_output_tokens", 1, 8000)):
            if not isinstance(rc.get(field), int) or not lo <= rc[field] <= hi:
                problems.append(f"{route}: {field} must be a whole number from {lo} to {hi}")
        if rc.get("model") == "cascade" and not isinstance(rc.get("cascade_threshold"), (int, float)):
            problems.append(f"{route}: a cascade needs a cascade_threshold")
    for flag in ("prompt_caching", "response_cache", "nightly_batch"):
        if not isinstance(config.get(flag), bool):
            problems.append(f"{flag} must be true or false")
    return problems


try:
    config = json.load(open(path))
except (OSError, ValueError) as e:
    print(f"FAIL  {path} can be read  ({e})")
    sys.exit(1)

problems = valid(config)
check("config.json is complete and valid", not problems, "; ".join(problems))
if problems:
    print(f"\n{bad} problem(s)")
    sys.exit(1)

base, mine = w.simulate(w.BASELINE), w.simulate(config)
ratio = mine["cost"] / base["cost"]
slowest = max(r["seconds"] for r in mine["rows"])

print(f"\n{'':22}{'baseline':>10}{'yours':>10}")
print(f"{'cost for the week ($)':22}{base['cost']:>10.2f}{mine['cost']:>10.2f}")
print(f"{'p95 latency (s)':22}{base['p95_seconds']:>10.2f}{mine['p95_seconds']:>10.2f}")
print(f"{'quality (%)':22}{base['quality']:>10.1f}{mine['quality']:>10.1f}")
for route in w.ROUTES:
    print(f"{'  ' + route:22}{base['quality_by_route'][route]:>10.1f}{mine['quality_by_route'][route]:>10.1f}")
print()

check(f"the week costs at most {COST_TARGET:.0%} of the baseline", ratio <= COST_TARGET, f"{ratio:.1%}")
check(f"overall quality drops by at most {OVERALL_DROP} point",
      mine["quality"] >= base["quality"] - OVERALL_DROP, f"{base['quality']} -> {mine['quality']}")
for route in w.ROUTES:
    b, m = base["quality_by_route"][route], mine["quality_by_route"][route]
    check(f"{route} quality drops by at most {ROUTE_DROP} points", m >= b - ROUTE_DROP, f"{b} -> {m}")
check("every must-pass case is still answered correctly", not mine["must_pass_failed"],
      ", ".join(mine["must_pass_failed"]))
check("p95 latency is no worse than the baseline", mine["p95_seconds"] <= base["p95_seconds"],
      f"{base['p95_seconds']}s -> {mine['p95_seconds']}s")
check(f"no request takes longer than {SLOWEST:.0f} seconds", slowest <= SLOWEST, f"slowest {slowest:.1f}s")

report = {k: v for k, v in mine.items() if k != "rows"}
report.update(baseline_cost=base["cost"], cost_ratio=round(ratio, 3), slowest_seconds=round(slowest, 2))
json.dump(report, open("cost_report.json", "w"), indent=2)
print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
sys.exit(1 if bad else 0)

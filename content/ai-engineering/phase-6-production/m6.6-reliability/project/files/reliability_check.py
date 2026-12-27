"""Check your resilience policy and your alert rules.

Usage: python reliability_check.py   (standard library only; needs sim.py, resilience.py and alerts.py beside it)
Every check prints PASS or FAIL. Results go to reliability_report.json.
"""
import json
import random
import sys

import sim

bad = 0
results = []


def check(name, ok, detail=""):
    global bad
    bad += not ok
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def p95(values):
    values = sorted(values)
    return values[int(0.95 * len(values))] if values else 0.0


def share(records, pred):
    return sum(1 for r in records if pred(r)) / len(records) if records else 0.0


# ---------------------------------------------------------------- the policy
from resilience import Policy

records, calls = sim.run(Policy())
answered = lambda r: r["answered_by"] is not None
avail = share(records, answered)
check("availability over six hours is at least 99.5%", avail >= 0.995, f"{avail:.4%}")
for inc in sim.INCIDENTS:
    window = [r for r in records if inc["start"] <= r["t"] < inc["end"]]
    a = share(window, answered)
    check(f"during the {inc['label']}, at least 98% of requests are answered", a >= 0.98, f"{a:.2%}")
lat_all = p95(r["latency"] for r in records)
check("p95 latency over the run is at most 3 s", lat_all <= 3.0, f"{lat_all:.2f} s")
slow = next(i for i in sim.INCIDENTS if i["name"] == "slow")
lat_slow = p95(r["latency"] for r in records if slow["start"] <= r["t"] < slow["end"])
check("p95 latency while the primary is slow is at most 6 s", lat_slow <= 6.0, f"{lat_slow:.2f} s")
for name in ("outage", "slow"):
    inc = next(i for i in sim.INCIDENTS if i["name"] == name)
    n = sum(1 for start, provider, _ in calls if provider == "primary" and inc["start"] <= start < inc["end"])
    check(f"the sick primary is left alone during the {inc['label']} (at most 300 calls in 10 minutes)", n <= 300,
          f"{n} calls")
per_req = len(calls) / len(records)
check("at most 1.3 provider calls per request (no retry storms)", per_req <= 1.3, f"{per_req:.2f}")
primary_calls = [c for c in calls if c[1] == "primary"]
limited = share(primary_calls, lambda c: c[2] == "rate_limited")
check("under 1% of primary calls are rate limited", limited < 0.01, f"{limited:.2%}")
for inc in sim.INCIDENTS:
    after = [r for r in records if inc["end"] + 60 <= r["t"] < inc["end"] + 300]
    back = share(after, lambda r: r["answered_by"] == "primary")
    check(f"back on the primary within a minute after the {inc['label']} ends (95% of answers)", back >= 0.95, f"{back:.1%}")
quality = sum(sim.QUALITY.get(r["answered_by"], 0.0) for r in records) / len(records)
check("average answer quality is at least 0.98 (the fallback is for emergencies)", quality >= 0.98, f"{quality:.4f}")

# ---------------------------------------------------------------- the alerts
from alerts import evaluate

WEEK = 7 * 24 * 60


def series(incidents, seed):
    rng = random.Random(seed)
    out = []
    for minute in range(WEEK):
        rate = rng.uniform(0.001, 0.003)
        for start, end, r in incidents:
            if start <= minute < end:
                rate = r
        bad_n = round(120 * rate)
        out.append({"good": 120 - bad_n, "total": 120})
    return out


def alerts_of(incidents, seed):
    try:
        return evaluate(series(incidents, seed))
    except Exception as e:
        return [{"severity": "error", "start": -1, "end": -1, "error": repr(e)}]


quiet = alerts_of([], 1)
check("a normal week raises no alert", not quiet, str(quiet[:3]))
blip = alerts_of([(5000, 5001, 0.3)], 2)
check("a one-minute blip of 30% errors raises no alert", not blip, str(blip[:3]))
outage = [a for a in alerts_of([(5000, 5020, 1.0)], 3) if a["severity"] == "page"]
check("a 20-minute outage pages within 5 minutes", bool(outage) and 5000 <= outage[0]["start"] <= 5005,
      str(outage[:2]))
check("the outage page stops within 35 minutes after the errors stop",
      bool(outage) and all(a["end"] <= 5055 for a in outage), str(outage[:2]))
medium = [a for a in alerts_of([(3000, 3300, 0.04)], 4) if a["severity"] == "page"]
check("a 4% error rate for 5 hours pages before it ends", bool(medium) and medium[0]["start"] < 3300, str(medium[:2]))
slow_burn = alerts_of([(3000, 3000 + 24 * 60, 0.02)], 5)
check("a 2% error rate for a day opens a ticket", any(a["severity"] == "ticket" for a in slow_burn), str(slow_burn[:3]))
check("a 2% error rate for a day does not page anyone", not any(a["severity"] == "page" for a in slow_burn),
      str(slow_burn[:3]))

json.dump(results, open("reliability_report.json", "w"), indent=2)
print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
sys.exit(1 if bad else 0)

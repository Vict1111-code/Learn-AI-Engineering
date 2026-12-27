"""Check plan.json: does it fit, meet the latency and quality targets, carry the peak with headroom, and cost close
to the cheapest plan that does?

Usage: python serving_check.py [plan.json]      (standard library only; needs serving_sim.py beside it)
Every check prints PASS or FAIL. The numbers go to serving_report.json.
"""
import json
import math
import sys

import serving_sim as s

WITHIN = 1.10   # at most 10% dearer than the cheapest plan that meets every target
path = sys.argv[1] if len(sys.argv) > 1 else "plan.json"
bad = 0


def check(name, ok, detail=""):
    global bad
    bad += not ok
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def search():
    """Brute force over every model, precision, GPU, GPUs per replica and batch size."""
    best = None
    for model in s.MODELS:
        for precision in s.BYTES_PER_PARAM:
            for gpu in s.GPUS:
                for n in (1, 2, 4, 8):
                    limit = s.max_batch(model, precision, gpu, n)
                    for b in sorted({b for b in (1, 2, 4, 8, 16, 32, 64, 128, 256, limit) if 1 <= b <= limit}):
                        one = {"model": model, "precision": precision, "gpu": gpu, "gpus_per_replica": n,
                               "max_batch": b, "replicas": 1}
                        replicas = max(1, math.ceil(s.TRAFFIC["peak_rps"] * s.TRAFFIC["headroom"]
                                                    / s.evaluate(one)["capacity_rps"]))
                        plan = {**one, "replicas": replicas}
                        if not s.feasible(plan):
                            cost = s.evaluate(plan)["monthly_cost"]
                            if best is None or cost < best[0]:
                                best = (cost, plan)
    return best


try:
    plan = json.load(open(path))
except (OSError, ValueError) as e:
    print(f"FAIL  {path} can be read  ({e})")
    sys.exit(1)

problems = []
if plan.get("model") not in s.MODELS:
    problems.append(f"model must be one of {sorted(s.MODELS)}")
if plan.get("precision") not in s.BYTES_PER_PARAM:
    problems.append(f"precision must be one of {sorted(s.BYTES_PER_PARAM)}")
if plan.get("gpu") not in s.GPUS:
    problems.append(f"gpu must be one of {sorted(s.GPUS)}")
if plan.get("gpus_per_replica") not in (1, 2, 4, 8):
    problems.append("gpus_per_replica must be 1, 2, 4 or 8")
for field in ("max_batch", "replicas"):
    if not isinstance(plan.get(field), int) or plan[field] < 1:
        problems.append(f"{field} must be a whole number of at least 1")
check("plan.json is complete and valid", not problems, "; ".join(problems))
if problems:
    print(f"\n{bad} problem(s)")
    sys.exit(1)

e = s.evaluate(plan)
broken = s.feasible(plan)
print(f"\nweights {e['weights_gb']} GB, KV cache {e['kv_mb_per_token']} MB per token, "
      f"room for {e['memory_max_batch']} sequences per replica")
print(f"TTFT {e['ttft_s']}s, time per output token {e['tpot_s']}s, p95 end-to-end {e['p95_e2e_s']}s")
print(f"capacity {e['capacity_rps']} req/s for {e['needed_rps']} needed; quality {e['quality']}")
print(f"monthly cost ${e['monthly_cost']:,.0f}; the hosted API would cost ${e['api_monthly_cost']:,.0f} at average traffic\n")


def has(word):
    return [b for b in broken if b.startswith(word)]


check("the batch fits in GPU memory beside the weights", not has("max_batch"), "; ".join(has("max_batch")))
check(f"quality is at least {s.SLO['quality']}", not has("quality"), "; ".join(has("quality")))
check(f"time to first token is at most {s.SLO['ttft_s']}s", not has("time to first"), "; ".join(has("time to first")))
check(f"time per output token is at most {s.SLO['tpot_s']}s", not has("time per output"), "; ".join(has("time per output")))
check(f"p95 end-to-end time is at most {s.SLO['p95_e2e_s']}s", not has("p95"), "; ".join(has("p95")))
check("capacity covers the peak with 30% headroom", not has("capacity"), "; ".join(has("capacity")))
best = search()
check(f"cost is within {WITHIN - 1:.0%} of the cheapest plan that meets every target",
      not broken and e["monthly_cost"] <= best[0] * WITHIN,
      f"yours ${e['monthly_cost']:,.0f}, cheapest ${best[0]:,.0f}" + ("" if not broken else "; and the plan fails a target"))

json.dump({**e, "plan": plan, "cheapest_monthly_cost": best[0]}, open("serving_report.json", "w"), indent=2)
print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
sys.exit(1 if bad else 0)

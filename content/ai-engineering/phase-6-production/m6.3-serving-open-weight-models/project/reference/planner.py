"""One way to find plan.json: for each option, take the largest batch that meets the latency targets, size the
replicas for the peak, and keep the cheapest plan that meets everything. Standard library only."""
import json
import math

import serving_sim as s

results = []
for model in s.MODELS:
    for precision in s.BYTES_PER_PARAM:
        if s.QUALITY[(model, precision)] < s.SLO["quality"]:
            continue                                   # no amount of hardware fixes quality
        for gpu in s.GPUS:
            for n in (1, 2, 4, 8):
                limit = s.max_batch(model, precision, gpu, n)
                if limit < 1:
                    continue                           # the weights alone do not fit
                # the largest batch whose decode step still meets the time-per-token target
                batch = 0
                for b in range(1, limit + 1):
                    if s.step_seconds(model, precision, gpu, n, b) <= s.SLO["tpot_s"]:
                        batch = b
                if batch == 0:
                    continue
                one = {"model": model, "precision": precision, "gpu": gpu, "gpus_per_replica": n,
                       "max_batch": batch, "replicas": 1}
                need = s.TRAFFIC["peak_rps"] * s.TRAFFIC["headroom"]
                plan = {**one, "replicas": math.ceil(need / s.evaluate(one)["capacity_rps"])}
                if not s.feasible(plan):
                    results.append((s.evaluate(plan)["monthly_cost"], plan))

results.sort(key=lambda r: (r[0], r[1]["gpus_per_replica"]))
for cost, plan in results[:8]:
    print(f"${cost:>9,.0f}  {plan['model']:8} {plan['precision']:5} {plan['replicas']} x {plan['gpus_per_replica']} {plan['gpu']:8} batch {plan['max_batch']}")
json.dump(results[0][1], open("plan.json", "w"), indent=2)
print("chosen:", results[0][1])

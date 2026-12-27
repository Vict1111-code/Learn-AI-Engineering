"""One way to find config.json: change one setting at a time, measure, keep what helps. Standard library only."""
import copy
import json

import workload as w

base = w.simulate(w.BASELINE)


def measure(config):
    s = w.simulate(config)
    return round(s["cost"] / base["cost"], 3), s["quality"], s["quality_by_route"], len(s["must_pass_failed"]), s["p95_seconds"]


config = copy.deepcopy(w.BASELINE)
print("baseline", measure(config))

# 1. Free wins: nothing about the answers changes.
config.update(prompt_caching=True, response_cache=True, nightly_batch=True)
print("caching and batch", measure(config))

# 2. Cap runaway outputs, then trim context per setting, keeping the smallest value that costs no quality.
for rc in config["routes"].values():
    rc["max_output_tokens"] = 800
for field, options in (("top_k", [5, 4, 3, 2, 1]), ("history_turns", [10, 8, 6, 4, 3, 2])):
    best = None
    for value in options:
        trial = copy.deepcopy(config)
        for rc in trial["routes"].values():
            rc[field] = value
        cost, quality, *_ = measure(trial)
        if quality >= base["quality"]:
            best = value
    for rc in config["routes"].values():
        rc[field] = best
    print(f"{field} = {best}", measure(config))

# 3. Per route: the cheapest model choice that keeps that route within 2 points and loses no must-pass case.
for route in w.ROUTES:
    options = [("small", None)] + [("cascade", t) for t in (0.3, 0.4, 0.5, 0.6)] + [("large", None)]
    for model, threshold in options:
        trial = copy.deepcopy(config)
        trial["routes"][route]["model"] = model
        if threshold is not None:
            trial["routes"][route]["cascade_threshold"] = threshold
        cost, quality, by_route, misses, p95 = measure(trial)
        if by_route[route] >= base["quality_by_route"][route] - 1.5 and misses == 0 and p95 <= base["p95_seconds"]:
            config = trial
            break
    print(route, config["routes"][route]["model"], measure(config))

json.dump(config, open("config.json", "w"), indent=2)
print("final", measure(config))

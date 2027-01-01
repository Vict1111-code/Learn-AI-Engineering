import math


def summarise(runs, param, metric):
    groups = {}
    for run in runs:
        if param not in run["params"] or metric not in run["metrics"]:
            continue
        value = run["metrics"][metric]
        if not math.isfinite(value):
            raise ValueError(f"metric {metric} is not a finite number")
        groups.setdefault(run["params"][param], []).append(value)
    return {
        v: {"n": len(xs), "mean": sum(xs) / len(xs), "min": min(xs), "max": max(xs)}
        for v, xs in sorted(groups.items(), key=lambda t: str(t[0]))
    }


def overlap(a, b):
    return a["min"] <= b["max"] and b["min"] <= a["max"]


def verdict(runs, param, metric, a, b, min_seeds=5, higher_is_better=True):
    s = summarise(runs, param, metric)
    if a not in s or b not in s or s[a]["n"] < min_seeds or s[b]["n"] < min_seeds:
        return "not enough seeds"
    sa, sb = s[a], s[b]
    if not higher_is_better:
        sa = {"min": -sa["max"], "max": -sa["min"]}
        sb = {"min": -sb["max"], "max": -sb["min"]}
    if sa["min"] > sb["max"]:
        return f"{a} is better"
    if sb["min"] > sa["max"]:
        return f"{b} is better"
    return "no clear difference"

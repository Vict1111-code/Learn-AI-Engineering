def summarise(runs, param, metric):
    raise NotImplementedError


def overlap(a, b):
    raise NotImplementedError


def verdict(runs, param, metric, a, b, min_seeds=5, higher_is_better=True):
    best = {}                                   # placeholder: compares single best runs, the classic mistake
    for run in runs:
        v = run["params"][param]
        best[v] = max(best.get(v, float("-inf")), run["metrics"][metric])
    return f"{a} is better" if best[a] > best[b] else f"{b} is better"

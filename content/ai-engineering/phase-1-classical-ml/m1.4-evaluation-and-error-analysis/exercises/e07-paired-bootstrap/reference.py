import numpy as np


def disagreements(y, pred_a, pred_b):
    y, a, b = np.asarray(y), np.asarray(pred_a), np.asarray(pred_b)
    ok_a, ok_b = a == y, b == y
    return int(np.sum(ok_a & ~ok_b)), int(np.sum(ok_b & ~ok_a))


def paired_bootstrap_diff(y, pred_a, pred_b, metric, n_boot=1000, alpha=0.05, seed=0):
    y, a, b = np.asarray(y), np.asarray(pred_a), np.asarray(pred_b)
    n = len(y)
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        diffs.append(metric(y[idx], b[idx]) - metric(y[idx], a[idx]))
    lo, hi = np.percentile(diffs, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(metric(y, b) - metric(y, a)), float(lo), float(hi)


def verdict(lo, hi):
    if lo > 0:
        return "B is better"
    if hi < 0:
        return "A is better"
    return "no clear winner"

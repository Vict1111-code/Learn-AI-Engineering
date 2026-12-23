import numpy as np


def bootstrap_ci(y_true, y_pred, metric, n_boot=1000, alpha=0.05, seed=0):
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    n = len(y_true)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        vals.append(metric(y_true[idx], y_pred[idx]))
    lo, hi = np.percentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)


def slice_report(y_true, y_pred, groups):
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    groups = np.asarray(groups)
    out = {}
    for g in sorted(set(groups.tolist())):
        m = groups == g
        out[g] = {"n": int(m.sum()), "accuracy": float(np.mean(y_true[m] == y_pred[m]))}
    return out


def worst_slice(report, min_n=1):
    eligible = [(v["accuracy"], g) for g, v in report.items() if v["n"] >= min_n]
    if not eligible:
        return None
    return min(eligible)[1]

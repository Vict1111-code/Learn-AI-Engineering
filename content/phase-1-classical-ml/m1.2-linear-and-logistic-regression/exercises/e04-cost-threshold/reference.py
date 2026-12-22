import numpy as np


def expected_cost(y_true, p, t, cost_fp, cost_fn) -> float:
    y = np.asarray(y_true).astype(int)
    pred = np.asarray(p, float) >= t
    fp = int(np.sum(pred & (y == 0)))
    fn = int(np.sum(~pred & (y == 1)))
    return float(fp * cost_fp + fn * cost_fn)


def best_threshold(y_true, p, cost_fp, cost_fn):
    cands = list(np.unique(np.asarray(p, float))) + [np.inf]
    costs = [expected_cost(y_true, p, t, cost_fp, cost_fn) for t in cands]
    i = int(np.argmin(costs))  # first minimum = smallest threshold
    return float(cands[i]), float(costs[i])

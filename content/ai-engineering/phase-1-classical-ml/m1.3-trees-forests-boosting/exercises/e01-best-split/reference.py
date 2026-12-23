import numpy as np


def _shares(y):
    y = np.asarray(y)
    if len(y) == 0:
        return np.array([])
    _, counts = np.unique(y, return_counts=True)
    return counts / counts.sum()


def gini(y) -> float:
    p = _shares(y)
    return float(1.0 - np.sum(p ** 2)) if len(p) else 0.0


def entropy(y) -> float:
    p = _shares(y)
    return float(-np.sum(p * np.log2(p))) if len(p) else 0.0


def best_split(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y)
    vals = np.unique(x)
    if len(vals) < 2:
        return None, 0.0
    parent = gini(y)
    n = len(y)
    best_t, best_gain = None, -1.0
    for lo, hi in zip(vals[:-1], vals[1:]):
        t = (lo + hi) / 2.0
        left = y[x <= t]
        right = y[x > t]
        gain = parent - (len(left) / n * gini(left) + len(right) / n * gini(right))
        if gain > best_gain + 1e-12:
            best_t, best_gain = float(t), float(gain)
    return best_t, best_gain

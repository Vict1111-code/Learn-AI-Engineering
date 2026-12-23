import numpy as np


def best_epoch(val):
    val = np.asarray(val, dtype=float)
    if np.isnan(val).all():
        raise ValueError("there is no usable validation loss")
    return int(np.nanargmin(val))


def diagnose(train, val, classes):
    t, v = np.asarray(train, dtype=float), np.asarray(val, dtype=float)
    if not (np.isfinite(t).all() and np.isfinite(v).all()):
        return "nan"
    if t[-1] > 3 * t[0]:
        return "exploding"
    if t[-1] > 0.95 * np.log(classes):
        return "flat"
    if (t[1:] > 1.2 * t[:-1]).mean() > 0.25:
        return "unstable"
    b = best_epoch(v)
    if v[-1] > 1.1 * v[b] and t[-1] < t[b]:
        return "overfitting"
    if v[-1] < 0.5 * t[-1]:
        return "suspicious"
    if t[-1] < 0.98 * t[-2] and v[-1] < 0.98 * v[-2]:
        return "not finished"
    return "healthy"


def dead_share(H):
    return float((H == 0).all(axis=0).mean())


def update_ratio(before, after):
    return float(np.linalg.norm(after - before) / np.linalg.norm(before))

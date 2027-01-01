import numpy as np
from numpy.polynomial import Polynomial


def _mse(p, x, y):
    return float(np.mean((p(np.asarray(x, dtype=float)) - np.asarray(y, dtype=float)) ** 2))


def validation_curve(x_tr, y_tr, x_va, y_va, degrees):
    out = []
    for d in degrees:
        p = Polynomial.fit(np.asarray(x_tr, dtype=float), np.asarray(y_tr, dtype=float), d)
        out.append((d, _mse(p, x_tr, y_tr), _mse(p, x_va, y_va)))
    return out


def learning_curve(x_tr, y_tr, x_va, y_va, degree, sizes):
    x_tr = np.asarray(x_tr, dtype=float)
    y_tr = np.asarray(y_tr, dtype=float)
    out = []
    for s in sizes:
        p = Polynomial.fit(x_tr[:s], y_tr[:s], degree)
        out.append((s, _mse(p, x_tr[:s], y_tr[:s]), _mse(p, x_va, y_va)))
    return out


def pick_degree(curve, tol=0.0):
    best = min(v for _, _, v in curve)
    return min(d for d, _, v in curve if v <= best + tol)


def diagnose(train_mse, val_mse, target_mse, gap_tol):
    if train_mse > target_mse:
        return "underfit"
    if val_mse - train_mse > gap_tol:
        return "overfit"
    return "good"

import numpy as np


def brier_score(y_true, p):
    y = np.asarray(y_true, float)
    p = np.asarray(p, float)
    return float(np.mean((p - y) ** 2))


def reliability_bins(y_true, p, n_bins=10):
    y = np.asarray(y_true, float)
    p = np.asarray(p, float)
    idx = np.minimum((p * n_bins).astype(int), n_bins - 1)
    out = []
    for b in range(n_bins):
        m = idx == b
        if m.any():
            out.append((float(p[m].mean()), float(y[m].mean()), int(m.sum())))
    return out


def expected_calibration_error(y_true, p, n_bins=10):
    n = len(np.asarray(y_true))
    return float(sum(c / n * abs(f - mp) for mp, f, c in reliability_bins(y_true, p, n_bins)))

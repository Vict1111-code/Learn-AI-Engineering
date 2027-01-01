import numpy as np


def fit_scaler(X):
    X = np.asarray(X, dtype=float)
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std == 0, 1.0, std)
    return mean, std


def apply_scaler(X, mean, std):
    return (np.asarray(X, dtype=float) - mean) / std


def curvature_ratio(X):
    X = np.asarray(X, dtype=float)
    eig = np.linalg.eigvalsh(X.T @ X / len(X))
    return float(eig.max() / eig.min())


def steps_to_fit(X, y, lr, tol=1e-6, max_steps=10000):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(y)
    w = np.zeros(X.shape[1])
    b = 0.0
    with np.errstate(all="ignore"):
        for step in range(max_steps + 1):
            r = X @ w + b - y
            loss = np.mean(r**2)
            if not np.isfinite(loss):
                return None
            gw = 2 * X.T @ r / n
            gb = 2 * np.mean(r)
            if max(np.abs(gw).max(), abs(gb)) < tol:
                return step
            if step == max_steps:
                return None
            w = w - lr * gw
            b = b - lr * gb
    return None

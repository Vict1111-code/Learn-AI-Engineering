import numpy as np


def _sigmoid(z):
    return np.exp(-np.logaddexp(0.0, -np.asarray(z, dtype=float)))


def forward(X, W1, b1, w2, b2):
    H = _sigmoid(np.asarray(X, dtype=float) @ np.asarray(W1, dtype=float) + np.asarray(b1, dtype=float))
    return _sigmoid(H @ np.asarray(w2, dtype=float) + float(b2))


def log_loss(y, p, eps=1e-15):
    y = np.asarray(y, dtype=float).ravel()
    p = np.asarray(p, dtype=float).ravel()
    if y.shape != p.shape:
        raise ValueError("y and p must have the same length")
    if y.size == 0:
        raise ValueError("no rows")
    if not np.all((y == 0) | (y == 1)):
        raise ValueError("labels must be 0 or 1")
    p = np.clip(p, eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def constant_log_loss(y):
    y = np.asarray(y, dtype=float).ravel()
    share = float(np.mean(y)) if y.size else 0.0
    return log_loss(y, np.full(y.shape, share))


def beats_constant(y, p, margin=0.0):
    return log_loss(y, p) < constant_log_loss(y) - margin

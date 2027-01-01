import numpy as np


def _labels(y, n):
    y = np.asarray(y, dtype=float)
    if len(y) != n or n == 0:
        raise ValueError("y and the predictions need the same, non-zero length")
    if not np.isin(y, (0.0, 1.0)).all():
        raise ValueError("labels must be 0 or 1")
    return y


def log_loss(y, p, eps: float = 1e-15) -> float:
    p = np.clip(np.asarray(p, dtype=float), eps, 1 - eps)
    y = _labels(y, len(p))
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def log_loss_from_logits(y, z) -> float:
    z = np.asarray(z, dtype=float)
    y = _labels(y, len(z))
    return float(np.mean(np.logaddexp(0.0, z) - y * z))


def cross_entropy_from_logits(Z, y) -> float:
    Z = np.asarray(Z, dtype=float)
    y = np.asarray(y, dtype=int)
    m = Z.max(axis=1, keepdims=True)
    log_softmax = Z - m - np.log(np.exp(Z - m).sum(axis=1, keepdims=True))
    return float(-log_softmax[np.arange(len(y)), y].mean())

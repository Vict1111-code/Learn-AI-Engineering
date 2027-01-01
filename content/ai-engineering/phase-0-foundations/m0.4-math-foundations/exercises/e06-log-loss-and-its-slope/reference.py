import numpy as np


def _labels(y):
    y = np.asarray(y, dtype=float)
    if not np.isin(y, (0.0, 1.0)).all():
        raise ValueError("labels must be 0 or 1")
    return y


def log_loss(y_true, p, eps: float = 1e-15) -> float:
    y, p = _labels(y_true), np.asarray(p, dtype=float)
    if y.shape != p.shape:
        raise ValueError(f"shapes differ: {y.shape} and {p.shape}")
    if np.isnan(p).any() or (p < 0).any() or (p > 1).any():
        raise ValueError("probabilities must be in [0, 1]")
    p = np.clip(p, eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def log_loss_from_logits(y_true, z) -> float:
    y, z = _labels(y_true), np.asarray(z, dtype=float)
    if y.shape != z.shape:
        raise ValueError(f"shapes differ: {y.shape} and {z.shape}")
    return float(np.mean(np.logaddexp(0.0, z) - y * z))


def logit_gradient(y_true, z) -> np.ndarray:
    y, z = _labels(y_true), np.asarray(z, dtype=float)
    if y.shape != z.shape:
        raise ValueError(f"shapes differ: {y.shape} and {z.shape}")
    e = np.exp(-np.abs(z))
    s = np.where(z >= 0, 1 / (1 + e), e / (1 + e))
    return (s - y) / y.size

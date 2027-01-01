import numpy as np


def log_loss(y, p, eps: float = 1e-15) -> float:
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))      # breaks for p = 0 or 1


def log_loss_from_logits(y, z) -> float:
    raise NotImplementedError


def cross_entropy_from_logits(Z, y) -> float:
    raise NotImplementedError

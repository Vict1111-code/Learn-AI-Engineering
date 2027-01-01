import numpy as np


def log_loss(y_true, p, eps: float = 1e-15) -> float:
    raise NotImplementedError


def log_loss_from_logits(y_true, z) -> float:
    raise NotImplementedError


def logit_gradient(y_true, z) -> np.ndarray:
    raise NotImplementedError

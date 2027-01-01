import numpy as np


def l2_penalty(weights, lam: float) -> float:
    raise NotImplementedError


def sgd_step(w, grad, lr: float, lam: float):
    return w - lr * grad                      # forgets the penalty


def shrink_after(lr: float, lam: float, steps: int) -> float:
    raise NotImplementedError


def ridge_fit(X, y, lam: float):
    raise NotImplementedError

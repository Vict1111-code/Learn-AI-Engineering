import numpy as np


def adam_l2(w, grad_fn, lr, wd, steps):
    raise NotImplementedError


def adamw(w, grad_fn, lr, wd, steps):
    w = np.array(w, dtype=float)
    for _ in range(steps):
        w = w - lr * (grad_fn(w) + wd * w)          # this is SGD with L2, not AdamW
    return w


def decay_factor(lr, wd, steps):
    raise NotImplementedError

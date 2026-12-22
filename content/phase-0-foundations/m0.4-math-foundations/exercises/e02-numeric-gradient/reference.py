import numpy as np


def numeric_grad(f, x: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    x = np.asarray(x, dtype="float64")
    g = np.zeros_like(x)
    for i in range(x.size):
        xp = x.copy(); xm = x.copy()
        xp[i] += eps; xm[i] -= eps
        g[i] = (f(xp) - f(xm)) / (2 * eps)
    return g


def grad_check(f, grad_f, x: np.ndarray, tol: float = 1e-6) -> bool:
    diff = np.max(np.abs(np.asarray(grad_f(x)) - numeric_grad(f, x)))
    return bool(diff < tol)

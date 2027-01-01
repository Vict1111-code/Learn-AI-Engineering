import numpy as np

B1, B2, EPS = 0.9, 0.999, 1e-8


def _adam(w, g, m, s, t, lr):
    m = B1 * m + (1 - B1) * g
    s = B2 * s + (1 - B2) * g * g
    m_hat = m / (1 - B1**t)
    s_hat = s / (1 - B2**t)
    return w - lr * m_hat / (np.sqrt(s_hat) + EPS), m, s


def adam_l2(w, grad_fn, lr, wd, steps):
    w = np.array(w, dtype=float)
    m = np.zeros_like(w)
    s = np.zeros_like(w)
    for t in range(1, steps + 1):
        g = np.asarray(grad_fn(w), dtype=float) + wd * w
        w, m, s = _adam(w, g, m, s, t, lr)
    return w


def adamw(w, grad_fn, lr, wd, steps):
    w = np.array(w, dtype=float)
    m = np.zeros_like(w)
    s = np.zeros_like(w)
    for t in range(1, steps + 1):
        w = w - lr * wd * w
        g = np.asarray(grad_fn(w), dtype=float)
        w, m, s = _adam(w, g, m, s, t, lr)
    return w


def decay_factor(lr, wd, steps):
    return (1 - lr * wd) ** steps

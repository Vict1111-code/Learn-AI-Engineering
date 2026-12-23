import numpy as np


def bernoulli_mle(flips: list) -> float:
    if len(flips) == 0:
        raise ValueError("no data")
    return float(sum(flips)) / len(flips)


def gaussian_mle(xs: np.ndarray) -> tuple:
    xs = np.asarray(xs, dtype="float64")
    return float(xs.mean()), float(xs.std(ddof=0))


def fit_line(x: np.ndarray, y: np.ndarray, lr: float = 0.01, steps: int = 5000) -> tuple:
    x = np.asarray(x, dtype="float64"); y = np.asarray(y, dtype="float64")
    mx, sx = x.mean(), x.std() or 1.0
    xs = (x - mx) / sx
    w = b = 0.0
    n = len(xs)
    for _ in range(steps):
        err = w * xs + b - y
        w -= lr * (2.0 / n) * float(np.dot(err, xs))
        b -= lr * (2.0 / n) * float(err.sum())
    # convert back: y = w*(x-mx)/sx + b
    w_orig = w / sx
    b_orig = b - w * mx / sx
    return float(w_orig), float(b_orig)

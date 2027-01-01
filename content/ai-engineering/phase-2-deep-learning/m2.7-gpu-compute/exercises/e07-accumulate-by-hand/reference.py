import numpy as np


def mse_grad(w, b, X, y):
    r = X @ w + b - y
    return 2 * X.T @ r / len(X), float(2 * r.mean())


def piece_weights(sizes: list[int]) -> list[float]:
    total = sum(sizes)
    return [s / total for s in sizes]


def accumulated_grad(w, b, X, y, sizes: list[int]):
    if sum(sizes) != len(X) or min(sizes) < 1:
        raise ValueError("the pieces must cover every row exactly once")
    gw, gb, start = np.zeros_like(w, dtype=float), 0.0, 0
    for size, weight in zip(sizes, piece_weights(sizes)):
        pw, pb = mse_grad(w, b, X[start:start + size], y[start:start + size])
        gw, gb, start = gw + weight * pw, gb + weight * pb, start + size
    return gw, gb

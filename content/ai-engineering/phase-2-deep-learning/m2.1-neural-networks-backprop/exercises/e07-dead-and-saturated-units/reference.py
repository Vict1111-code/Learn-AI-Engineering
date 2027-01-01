import numpy as np


def _z(X, W, b):
    return np.asarray(X, dtype=float) @ np.asarray(W, dtype=float) + np.asarray(b, dtype=float)


def dead_relu_units(X, W, b):
    Z = _z(X, W, b)
    return [int(j) for j in np.where(np.all(Z <= 0, axis=0))[0]]


def saturated_share(X, W, b, threshold=0.99):
    H = np.tanh(_z(X, W, b))
    return np.mean(np.abs(H) > threshold, axis=0)


def mean_slope(X, W, b, activation):
    Z = _z(X, W, b)
    if activation == "relu":
        return float(np.mean(Z > 0))
    if activation == "tanh":
        return float(np.mean(1 - np.tanh(Z) ** 2))
    raise ValueError(f"unknown activation: {activation}")


def health_report(X, W, b):
    units = int(np.asarray(W).shape[1])
    dead = len(dead_relu_units(X, W, b))
    return {"units": units, "dead": dead, "dead_share": dead / units}

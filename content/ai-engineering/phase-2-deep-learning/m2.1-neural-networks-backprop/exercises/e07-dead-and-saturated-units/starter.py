import numpy as np


def dead_relu_units(X, W, b):
    Z = np.asarray(X) @ np.asarray(W) + np.asarray(b)
    return [int(j) for j in np.where(np.any(Z <= 0, axis=0))[0]]   # "any" is not "every"


def saturated_share(X, W, b, threshold=0.99):
    raise NotImplementedError


def mean_slope(X, W, b, activation):
    raise NotImplementedError


def health_report(X, W, b):
    raise NotImplementedError

import numbers

import numpy as np


def confusion(a, b, k):
    a, b = list(a), list(b)
    if not a or len(a) != len(b):
        raise ValueError("need two non-empty label lists of the same length")
    if k < 2:
        raise ValueError("k must be at least 2")
    table = np.zeros((k, k))
    for x, y in zip(a, b):
        if not (isinstance(x, numbers.Integral) and isinstance(y, numbers.Integral)) or not (0 <= x < k and 0 <= y < k):
            raise ValueError(f"labels must be whole numbers from 0 to {k - 1}")
        table[x, y] += 1
    return table


def weight_matrix(k, weights="quadratic"):
    i, j = np.meshgrid(np.arange(k), np.arange(k), indexing="ij")
    d = np.abs(i - j) / (k - 1)
    if weights == "linear":
        return d
    if weights == "quadratic":
        return d ** 2
    raise ValueError("weights must be 'linear' or 'quadratic'")


def weighted_kappa(a, b, k, weights="quadratic"):
    O = confusion(a, b, k)
    W = weight_matrix(k, weights)
    E = np.outer(O.sum(axis=1), O.sum(axis=0)) / O.sum()
    expected = (W * E).sum()
    if expected == 0:
        return 1.0
    return float(1 - (W * O).sum() / expected)

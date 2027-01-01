import numpy as np


def confusion(a, b, k):
    raise NotImplementedError


def weight_matrix(k, weights="quadratic"):
    raise NotImplementedError


def weighted_kappa(a, b, k, weights="quadratic"):
    return sum(x == y for x, y in zip(a, b)) / len(a)      # placeholder: plain agreement

import numpy as np


def contingency(a, b):
    raise NotImplementedError


def adjusted_rand_index(a, b):
    a, b = list(a), list(b)
    return sum(x == y for x, y in zip(a, b)) / len(a)     # placeholder: plain matching, not adjusted


def bootstrap_stability(X, k, cluster_fn, repeats=20, seed=0):
    raise NotImplementedError

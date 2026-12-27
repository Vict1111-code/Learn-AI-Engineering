import math

import numpy as np


def accuracy(results):
    if len(results) == 0:
        raise ValueError("no results")
    return float(np.mean(np.asarray(results, dtype=bool)))


def paired_counts(a, b):
    if len(a) != len(b):
        raise ValueError(f"{len(a)} results against {len(b)}: both models must answer the same questions")
    a, b = np.asarray(a, dtype=bool), np.asarray(b, dtype=bool)
    return {"both": int((a & b).sum()), "only_a": int((a & ~b).sum()), "only_b": int((~a & b).sum()), "neither": int((~a & ~b).sum())}


def sign_test_p(only_a, only_b):
    n = only_a + only_b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(only_a, only_b) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def bootstrap_interval(a, b, n=10000, seed=0, level=0.95):
    a, b = np.asarray(a, dtype=bool), np.asarray(b, dtype=bool)
    idx = np.random.default_rng(seed).integers(0, len(a), size=(n, len(a)))
    diff = b[idx].mean(axis=1) - a[idx].mean(axis=1)
    lo, hi = np.percentile(diff, [100 * (1 - level) / 2, 100 * (1 - (1 - level) / 2)])
    return float(lo), float(hi)

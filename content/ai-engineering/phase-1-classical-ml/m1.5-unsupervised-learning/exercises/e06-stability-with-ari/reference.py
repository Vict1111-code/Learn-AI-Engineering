from math import comb

import numpy as np


def contingency(a, b):
    a, b = list(a), list(b)
    if len(a) != len(b) or not a:
        raise ValueError("need two non-empty label lists of the same length")
    rows, cols = sorted(set(a)), sorted(set(b))
    ri = {x: i for i, x in enumerate(rows)}
    ci = {x: j for j, x in enumerate(cols)}
    table = np.zeros((len(rows), len(cols)), dtype=int)
    for x, y in zip(a, b):
        table[ri[x], ci[y]] += 1
    return table


def adjusted_rand_index(a, b):
    table = contingency(a, b)
    n = int(table.sum())
    index = sum(comb(int(v), 2) for v in table.ravel())
    sum_a = sum(comb(int(v), 2) for v in table.sum(axis=1))
    sum_b = sum(comb(int(v), 2) for v in table.sum(axis=0))
    expected = sum_a * sum_b / comb(n, 2) if n > 1 else 0.0
    best = (sum_a + sum_b) / 2
    if best == expected:
        return 1.0
    return (index - expected) / (best - expected)


def bootstrap_stability(X, k, cluster_fn, repeats=20, seed=0):
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    X = np.asarray(X, float)
    n = len(X)
    reference = np.asarray(cluster_fn(X, k, seed))
    rng = np.random.default_rng(seed)
    scores = []
    for r in range(repeats):
        idx = rng.integers(0, n, n)
        labels = cluster_fn(X[idx], k, seed + 1 + r)
        scores.append(adjusted_rand_index(reference[idx].tolist(), list(labels)))
    return float(np.mean(scores)), scores

import math

import numpy as np


def standard_error(p, n):
    if n <= 0 or not 0 <= p <= 1:
        raise ValueError("need n > 0 and an accuracy between 0 and 1")
    return math.sqrt(p * (1 - p) / n)


def interval(p, n, z=1.96):
    se = standard_error(p, n)
    return max(0.0, p - z * se), min(1.0, p + z * se)


def bootstrap_interval(results, n_boot=2000, seed=0, level=0.95):
    results = np.asarray(results, float)
    n = len(results)
    idx = np.random.default_rng(seed).integers(0, n, size=(n_boot, n))
    accs = results[idx].mean(axis=1)
    return float(np.quantile(accs, (1 - level) / 2)), float(np.quantile(accs, (1 + level) / 2))


def tied_with_leader(scores, n):
    leader = sorted(scores, key=lambda m: (-scores[m], m))[0]
    best = scores[leader]
    se_best = standard_error(best, n)
    return sorted(m for m, p in scores.items()
                  if m != leader and best - p <= 1.96 * math.sqrt(se_best ** 2 + standard_error(p, n) ** 2))


def questions_needed(p, half_width, z=1.96):
    n = max(1, math.ceil(z * z * p * (1 - p) / half_width ** 2))
    while z * standard_error(p, n) > half_width:
        n += 1
    return n

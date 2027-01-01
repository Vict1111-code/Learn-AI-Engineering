import numpy as np


def standardise(X):
    X = np.asarray(X, float)
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std == 0, 1.0, std)
    return (X - mean) / std, mean, std


def uniform_like(X, seed):
    X = np.asarray(X, float)
    rng = np.random.default_rng(seed)
    return rng.uniform(X.min(axis=0), X.max(axis=0), size=X.shape)


def baseline_scores(X, k, score_fn, repeats=5, seed=0):
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    return [float(score_fn(uniform_like(X, seed + r), k)) for r in range(repeats)]


def verdict(real_score, baseline, margin=0.05):
    if not baseline:
        raise ValueError("no baseline scores")
    if real_score > max(baseline) + margin:
        return "structure"
    return "no better than noise"

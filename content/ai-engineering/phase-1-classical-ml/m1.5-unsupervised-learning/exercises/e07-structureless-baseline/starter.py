import numpy as np


def standardise(X):
    raise NotImplementedError


def uniform_like(X, seed):
    return np.random.default_rng(seed).uniform(0, 1, size=np.shape(X))   # placeholder: ignores the ranges


def baseline_scores(X, k, score_fn, repeats=5, seed=0):
    raise NotImplementedError


def verdict(real_score, baseline, margin=0.05):
    return "structure"

import numpy as np


def permutation_importance(predict, X, y, metric, n_repeats=5, seed=0):
    raise NotImplementedError


def rank_features(importances, names):
    return list(names)

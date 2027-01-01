import numpy as np


def pav(values):
    return np.maximum.accumulate(np.asarray(values, dtype=float))


def fit_isotonic(scores, y):
    raise NotImplementedError


def apply_isotonic(model, new_scores):
    raise NotImplementedError

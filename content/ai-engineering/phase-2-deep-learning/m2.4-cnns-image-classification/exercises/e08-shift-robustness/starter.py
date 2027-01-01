import numpy as np


def shift(X, dy, dx):
    return np.roll(np.asarray(X), (dy, dx), axis=(1, 2))      # wraps around instead of filling with zeros


def robustness(predict, X, y, shifts):
    raise NotImplementedError


def accuracy_drop(report):
    raise NotImplementedError


def worst_shift(report):
    raise NotImplementedError

import numpy as np


def fit_range(X_train):
    X = np.asarray(X_train, dtype=float)
    return X.min(axis=0), X.max(axis=0)


def _flags(X, lo, hi):
    X = np.asarray(X, dtype=float)
    return (X < lo) | (X > hi)


def outside_range(X, lo, hi):
    return _flags(X, lo, hi).any(axis=1)


def count_outside(X, lo, hi):
    return _flags(X, lo, hi).sum(axis=0).astype(int)


def extrapolation_split(x, frac=0.7):
    order = np.argsort(np.asarray(x), kind="stable")
    n_train = int(round(len(order) * frac))
    return np.sort(order[:n_train]), np.sort(order[n_train:])

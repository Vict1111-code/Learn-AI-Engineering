import numpy as np


def fit_scaler(X):
    X = np.asarray(X, dtype=float)
    return X.mean(axis=0), X.std(axis=0)          # a constant column gives std 0


def apply_scaler(X, mean, std):
    raise NotImplementedError


def curvature_ratio(X):
    raise NotImplementedError


def steps_to_fit(X, y, lr, tol=1e-6, max_steps=10000):
    raise NotImplementedError

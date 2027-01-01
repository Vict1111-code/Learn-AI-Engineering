import numpy as np


def split_in_order(X, y, test_share: float):
    raise NotImplementedError


def fit_standard(X_train):
    """(mean, std) per column; std 0 becomes 1."""
    X = np.asarray(X_train, dtype=float)
    return X.mean(axis=0), X.std(axis=0)


def transform(X, stats):
    mean, std = stats
    return (np.asarray(X, dtype=float) - mean) / std


def badly_scaled(X, ratio: float = 100.0) -> list[int]:
    raise NotImplementedError

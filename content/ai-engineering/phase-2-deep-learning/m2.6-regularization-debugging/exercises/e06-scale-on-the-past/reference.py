import numpy as np


def split_in_order(X, y, test_share: float):
    if not 0 < test_share < 1:
        raise ValueError("test_share must be between 0 and 1")
    n_test = max(1, int(len(X) * test_share))
    if n_test >= len(X):
        raise ValueError("no rows left for training")
    cut = len(X) - n_test
    return X[:cut], X[cut:], y[:cut], y[cut:]


def fit_standard(X_train):
    """(mean, std) per column; std 0 becomes 1."""
    X = np.asarray(X_train, dtype=float)
    std = X.std(axis=0)
    return X.mean(axis=0), np.where(std == 0, 1.0, std)


def transform(X, stats):
    mean, std = stats
    return (np.asarray(X, dtype=float) - mean) / std


def badly_scaled(X, ratio: float = 100.0) -> list[int]:
    std = np.asarray(X, dtype=float).std(axis=0)
    middle = np.median(std)
    return [j for j, s in enumerate(std.tolist()) if s > ratio * middle or s * ratio < middle]

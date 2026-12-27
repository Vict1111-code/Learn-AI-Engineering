import numpy as np


def standardize(X_train, X_test):
    """Standardize both sets using the TRAINING mean and std."""
    mean = X_train.mean(axis=0)
    std = X_train.std(axis=0)
    std = np.where(std == 0, 1, std)
    return (X_train - mean) / std, (X_test - mean) / std

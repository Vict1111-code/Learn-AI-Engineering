import numpy as np


def fit_scaler(X_train):
    X = np.asarray(X_train, dtype=float)
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std == 0, 1.0, std)
    return mean, std


def transform(X, mean, std):
    return (np.asarray(X, dtype=float) - mean) / std


def unscale_weights(w, mean, std):
    w = np.asarray(w, dtype=float)
    slopes = w[1:] / std
    intercept = w[0] - np.sum(w[1:] * mean / std)
    return np.concatenate([[intercept], slopes])

import numpy as np


def fit_scaler(X_train):
    X = np.asarray(X_train, dtype=float)
    return X.mean(axis=0), X.std(axis=0)


def transform(X, mean, std):
    raise NotImplementedError


def unscale_weights(w, mean, std):
    raise NotImplementedError

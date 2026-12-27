import numpy as np


def fit(X, y):
    labels = np.unique(y)
    centres = np.array([X[y == c].mean(axis=0) for c in labels])
    return labels, centres


def predict(X, labels, centres):
    dists = np.linalg.norm(X[:, None, :] - centres[None, :, :], axis=2)
    return labels[dists.argmax(axis=1)]          # TODO: nearest, not farthest

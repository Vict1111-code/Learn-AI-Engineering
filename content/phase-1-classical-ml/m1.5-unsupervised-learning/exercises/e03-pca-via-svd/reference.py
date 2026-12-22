import numpy as np


def pca_fit(X, n_components):
    X = np.asarray(X, float)
    mean = X.mean(axis=0)
    _, S, Vt = np.linalg.svd(X - mean, full_matrices=False)
    comps = Vt[:n_components].copy()
    for j in range(len(comps)):
        if comps[j][np.argmax(np.abs(comps[j]))] < 0:
            comps[j] = -comps[j]
    ratio = (S ** 2 / np.sum(S ** 2))[:n_components]
    return mean, comps, ratio


def pca_transform(X, mean, components):
    return (np.asarray(X, float) - mean) @ components.T


def pca_inverse(Z, mean, components):
    return np.asarray(Z, float) @ components + mean


def reconstruction_error(X, n_components):
    X = np.asarray(X, float)
    mean, comps, _ = pca_fit(X, n_components)
    R = pca_inverse(pca_transform(X, mean, comps), mean, comps)
    return float(np.mean((X - R) ** 2))

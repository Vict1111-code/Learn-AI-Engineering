import numpy as np


def covariance_matrix(X):
    X = np.asarray(X, float)
    if len(X) < 2:
        raise ValueError("need at least two rows")
    Xc = X - X.mean(axis=0)
    return Xc.T @ Xc / (len(X) - 1)


def pca_eig(X, n_components):
    X = np.asarray(X, float)
    mean = X.mean(axis=0)
    values, vectors = np.linalg.eigh(covariance_matrix(X))
    order = np.argsort(values)[::-1]
    values = np.clip(values[order], 0.0, None)
    vectors = vectors[:, order].T
    for j in range(len(vectors)):
        if vectors[j][np.argmax(np.abs(vectors[j]))] < 0:
            vectors[j] = -vectors[j]
    ratio = values / values.sum()
    return mean, vectors[:n_components].copy(), values[:n_components].copy(), ratio[:n_components].copy()


def components_for(ratios, target):
    if not 0 < target <= 1:
        raise ValueError("target must be in (0, 1]")
    total = 0.0
    for i, r in enumerate(ratios, start=1):
        total += r
        if total >= target - 1e-12:
            return i
    return len(ratios)

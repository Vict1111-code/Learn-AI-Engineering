import numpy as np


def silhouette_samples(X, labels):
    X = np.asarray(X, float)
    labels = np.asarray(labels)
    n = len(X)
    ids = sorted(set(labels.tolist()))
    if len(ids) < 2:
        return np.zeros(n)
    D = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(axis=2))
    out = np.zeros(n)
    for i in range(n):
        own = labels == labels[i]
        if own.sum() == 1:
            continue
        a = D[i, own].sum() / (own.sum() - 1)
        b = min(D[i, labels == g].mean() for g in ids if g != labels[i])
        out[i] = (b - a) / max(a, b)
    return out


def silhouette_score(X, labels):
    return float(silhouette_samples(X, labels).mean())

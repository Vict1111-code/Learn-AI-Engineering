import numpy as np


def kmeanspp_init(X, k, seed):
    X = np.asarray(X, float)
    rng = np.random.default_rng(seed)
    centers = [X[rng.integers(len(X))]]
    for _ in range(1, k):
        d2 = np.min(((X[:, None, :] - np.array(centers)[None, :, :]) ** 2).sum(axis=2), axis=1)
        total = d2.sum()
        p = d2 / total if total > 0 else np.full(len(X), 1 / len(X))
        centers.append(X[rng.choice(len(X), p=p)])
    return np.array(centers, float)


def assign(X, centers):
    X = np.asarray(X, float)
    d2 = ((X[:, None, :] - np.asarray(centers)[None, :, :]) ** 2).sum(axis=2)
    return np.argmin(d2, axis=1)


def update_centers(X, labels, centers):
    X = np.asarray(X, float)
    new = np.array(centers, float)
    for j in range(len(new)):
        m = labels == j
        if m.any():
            new[j] = X[m].mean(axis=0)
    return new


def inertia(X, labels, centers):
    X = np.asarray(X, float)
    return float(((X - np.asarray(centers)[labels]) ** 2).sum())


def kmeans(X, k, seed=0, max_iter=100):
    X = np.asarray(X, float)
    centers = kmeanspp_init(X, k, seed)
    labels = assign(X, centers)
    for _ in range(max_iter):
        centers = update_centers(X, labels, centers)
        new_labels = assign(X, centers)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
    return centers, labels, inertia(X, labels, centers)

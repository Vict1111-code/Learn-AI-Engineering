import numpy as np


def permutation_importance(predict, X, y, metric, n_repeats=5, seed=0):
    X = np.asarray(X)
    base = metric(y, predict(X))
    rng = np.random.default_rng(seed)
    out = np.zeros(X.shape[1])
    for j in range(X.shape[1]):
        drops = []
        for _ in range(n_repeats):
            Xs = X.copy()
            Xs[:, j] = rng.permutation(Xs[:, j])
            drops.append(base - metric(y, predict(Xs)))
        out[j] = np.mean(drops)
    return out


def rank_features(importances, names):
    order = sorted(range(len(names)), key=lambda i: -float(importances[i]))
    return [names[i] for i in order]

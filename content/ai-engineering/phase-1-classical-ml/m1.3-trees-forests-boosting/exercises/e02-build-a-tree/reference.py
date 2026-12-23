import numpy as np


def _gini(y):
    if len(y) == 0:
        return 0.0
    _, c = np.unique(y, return_counts=True)
    p = c / c.sum()
    return float(1.0 - np.sum(p ** 2))


def _majority(y):
    labels, counts = np.unique(y, return_counts=True)
    return labels[np.argmax(counts)].item()


def _best_split(X, y, min_leaf):
    parent = _gini(y)
    n = len(y)
    best = (None, None, 1e-12)  # feature, threshold, gain (must beat 1e-12)
    for j in range(X.shape[1]):
        vals = np.unique(X[:, j])
        for lo, hi in zip(vals[:-1], vals[1:]):
            t = (lo + hi) / 2.0
            mask = X[:, j] <= t
            nl = int(mask.sum())
            if nl < min_leaf or n - nl < min_leaf:
                continue
            gain = parent - (nl / n * _gini(y[mask]) + (n - nl) / n * _gini(y[~mask]))
            if gain > best[2] + 1e-12:
                best = (j, float(t), float(gain))
    return best


def _grow(X, y, depth, max_depth, min_leaf):
    leaf = {"leaf": _majority(y), "n": int(len(y))}
    if depth >= max_depth or _gini(y) == 0.0:
        return leaf
    j, t, _ = _best_split(X, y, min_leaf)
    if j is None:
        return leaf
    mask = X[:, j] <= t
    return {"feature": int(j), "threshold": t,
            "left": _grow(X[mask], y[mask], depth + 1, max_depth, min_leaf),
            "right": _grow(X[~mask], y[~mask], depth + 1, max_depth, min_leaf)}


def build_tree(X, y, max_depth: int, min_samples_leaf: int = 1) -> dict:
    return _grow(np.asarray(X, float), np.asarray(y), 0, max_depth, min_samples_leaf)


def predict_tree(tree: dict, X):
    X = np.asarray(X, float)
    out = []
    for row in X:
        node = tree
        while "leaf" not in node:
            node = node["left"] if row[node["feature"]] <= node["threshold"] else node["right"]
        out.append(node["leaf"])
    return np.array(out)

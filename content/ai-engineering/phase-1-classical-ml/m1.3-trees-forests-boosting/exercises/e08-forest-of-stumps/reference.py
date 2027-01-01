import numpy as np


def _gini_rows(counts):
    """Gini impurity of each row of a (k, n_classes) array of class counts."""
    n = counts.sum(axis=1, keepdims=True)
    p = counts / np.where(n == 0, 1, n)
    return 1 - np.sum(p ** 2, axis=1)


def best_stump(X, y, features):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y)
    labels = np.unique(y)
    n = len(y)
    total = np.array([np.sum(y == k) for k in labels], dtype=float)
    majority = int(labels[np.argmax(total)])          # labels are sorted: ties -> smallest
    parent = _gini_rows(total[None, :])[0]
    best = None
    for j in features:
        order = np.argsort(X[:, j], kind="stable")
        xs = X[order, j]
        onehot = (y[order][:, None] == labels[None, :]).astype(float)
        left = np.cumsum(onehot, axis=0)[:-1]          # counts with the first i+1 rows on the left
        cut = np.where(xs[1:] > xs[:-1])[0]            # only between distinct values
        if len(cut) == 0:
            continue
        left = left[cut]
        right = total - left
        n_left = (cut + 1).astype(float)
        gains = parent - (n_left / n * _gini_rows(left) + (n - n_left) / n * _gini_rows(right))
        i = int(np.argmax(gains >= gains.max() - 1e-12))
        if best is None or gains[i] > best[0] + 1e-12:
            t = float((xs[cut[i]] + xs[cut[i] + 1]) / 2)
            best = (gains[i], j, t, int(labels[np.argmax(left[i])]), int(labels[np.argmax(right[i])]))
    if best is None:
        return (None, None, majority, majority)
    return best[1:]


def fit_forest(X, y, n_trees, max_features, seed):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y)
    n, d = X.shape
    rng = np.random.default_rng(seed)
    forest = []
    for _ in range(n_trees):
        rows = rng.integers(0, n, size=n)
        feats = sorted(rng.choice(d, size=max_features, replace=False).tolist())
        forest.append(best_stump(X[rows], y[rows], feats))
    return forest


def predict_forest(forest, X, n_classes):
    X = np.asarray(X, dtype=float)
    votes = np.zeros((len(X), n_classes))
    rows = np.arange(len(X))
    for feature, t, left, right in forest:
        if feature is None:
            votes[:, left] += 1
        else:
            choice = np.where(X[:, feature] <= t, left, right)
            votes[rows, choice] += 1
    return np.argmax(votes, axis=1)


def per_class_recall(y, pred, n_classes):
    y = np.asarray(y)
    pred = np.asarray(pred)
    out = []
    for k in range(n_classes):
        m = y == k
        out.append(float(np.mean(pred[m] == k)) if m.any() else None)
    return out

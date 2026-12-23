import numpy as np


def confusion(y, P):
    C = np.zeros((P.shape[1], P.shape[1]), dtype=int)
    np.add.at(C, (y, P.argmax(axis=1)), 1)
    return C


def per_class(C):
    hit = np.diag(C).astype(float)

    def share(total):
        return np.divide(hit, total, out=np.full(len(hit), np.nan), where=total > 0)
    return share(C.sum(axis=1)), share(C.sum(axis=0))


def top_confusions(C, names, n):
    pairs = [(-C[i, j], i, j) for i in range(len(C)) for j in range(len(C)) if i != j and C[i, j] > 0]
    return [(names[i], names[j], int(-c)) for c, i, j in sorted(pairs)[:n]]


def worst_failures(y, P, n):
    wrong = np.flatnonzero(P.argmax(axis=1) != y)
    return wrong[np.argsort(-P[wrong].max(axis=1), kind="stable")][:n]


def accept_rate(y, P, threshold):
    decided = P.max(axis=1) >= threshold
    if not decided.any():
        return 0.0, float("nan")
    return float(decided.mean()), float((P.argmax(axis=1) == y)[decided].mean())

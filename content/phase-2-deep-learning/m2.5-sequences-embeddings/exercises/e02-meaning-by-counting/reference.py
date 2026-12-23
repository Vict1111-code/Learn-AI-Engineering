import numpy as np


def ppmi(C):
    expected = np.outer(C.sum(axis=1), C.sum(axis=0)) / max(C.sum(), 1)
    ratio = np.divide(C, expected, out=np.ones(C.shape), where=C > 0)
    return np.maximum(np.log(ratio), 0)


def embed(M, dim):
    U, S, _ = np.linalg.svd(M)
    return U[:, :dim] * np.sqrt(S[:dim])


def _unit(E):
    norm = np.linalg.norm(E, axis=1, keepdims=True)
    return np.divide(E, norm, out=np.zeros(E.shape), where=norm > 0)


def nearest(E, i, k):
    unit = _unit(E)
    similarity = unit @ unit[i]
    similarity[i] = -np.inf
    return [int(j) for j in np.argsort(-similarity, kind="stable")[:min(k, len(E) - 1)]]


def analogy(E, a, b, c, k=1):
    unit = _unit(E)
    similarity = unit @ (unit[b] - unit[a] + unit[c])      # the length of the target is the same for every row
    similarity[[a, b, c]] = -np.inf
    return [int(j) for j in np.argsort(-similarity, kind="stable")[:k]]

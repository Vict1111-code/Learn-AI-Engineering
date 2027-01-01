import math

import numpy as np


def fill_with_user_means(R):
    R = np.asarray(R, float)
    known = ~np.isnan(R)
    if not known.any():
        raise ValueError("no ratings at all")
    overall = float(R[known].mean())
    means = np.array([R[u][known[u]].mean() if known[u].any() else overall for u in range(len(R))])
    filled = np.where(known, R, means[:, None])
    return filled, means


def low_rank(R, rank):
    filled, means = fill_with_user_means(R)
    centred = filled - means[:, None]
    if rank <= 0:
        return np.broadcast_to(means[:, None], filled.shape).copy()
    U, S, Vt = np.linalg.svd(centred, full_matrices=False)
    return U[:, :rank] * S[:rank] @ Vt[:rank] + means[:, None]


def rmse_on(triples, P):
    if not triples:
        raise ValueError("nothing to score")
    return math.sqrt(sum((P[u, i] - r) ** 2 for u, i, r in triples) / len(triples))


def recommend(R, P, user, n):
    R = np.asarray(R, float)
    unseen = [i for i in range(R.shape[1]) if np.isnan(R[user, i])]
    unseen.sort(key=lambda i: (-P[user, i], i))
    return unseen[:n]

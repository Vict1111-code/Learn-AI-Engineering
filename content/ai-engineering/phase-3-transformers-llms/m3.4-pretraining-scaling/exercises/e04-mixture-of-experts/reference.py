import math

import numpy as np


def _softmax(s):
    e = np.exp(s - s.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def route(scores, k):
    chosen = np.argsort(-scores, axis=-1, kind="stable")[:, :k]
    return chosen, _softmax(np.take_along_axis(scores, chosen, axis=-1))


def moe_forward(x, router, w1, w2, k):
    chosen, weights = route(x @ router, k)
    out = np.zeros_like(x, dtype=float)
    for e in range(w1.shape[0]):
        token, slot = np.nonzero(chosen == e)
        if len(token):
            y = np.maximum(x[token] @ w1[e], 0) @ w2[e]
            np.add.at(out, token, weights[token, slot][:, None] * y)
    return out


def balance_loss(scores, chosen):
    E = scores.shape[-1]
    f = np.bincount(chosen.ravel(), minlength=E) / chosen.size
    p = _softmax(scores).mean(axis=0)
    return float(E * (f * p).sum())


def dropped_share(chosen, E, capacity_factor):
    capacity = math.ceil(capacity_factor * chosen.size / E)
    used, dropped = np.zeros(E, int), 0
    for row in chosen:
        for e in row:
            if used[e] < capacity:
                used[e] += 1
            else:
                dropped += 1
    return dropped / chosen.size


def parameter_counts(shared, per_expert, E, k):
    return shared + E * per_expert, shared + k * per_expert

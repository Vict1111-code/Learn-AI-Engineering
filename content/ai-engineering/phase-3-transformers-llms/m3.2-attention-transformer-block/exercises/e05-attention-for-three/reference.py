import numpy as np


def softmax_t(scores, temperature=1.0):
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    z = np.asarray(scores, dtype=float) / temperature
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def one_query(q, K, V):
    q, K, V = (np.asarray(a, dtype=float) for a in (q, K, V))
    weights = softmax_t(K @ q / np.sqrt(q.shape[-1]))
    return weights, weights @ V


def entropy(weights):
    w = np.asarray(weights, dtype=float)
    w = w[w > 0]
    return float(-(w * np.log(w)).sum())


def score_spread(d, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    Q = rng.standard_normal((n, d))
    K = rng.standard_normal((n, d))
    raw = (Q * K).sum(axis=1)
    return float(raw.std()), float((raw / np.sqrt(d)).std())

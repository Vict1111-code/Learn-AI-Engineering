import numpy as np


def self_attention(x, wq, wk, wv, causal=False):
    x = np.asarray(x, dtype=float)
    q, k, v = x @ wq, x @ wk, x @ wv
    scores = q @ k.T / np.sqrt(k.shape[-1])
    if causal:
        t = x.shape[0]
        scores = np.where(np.tril(np.ones((t, t), dtype=bool)), scores, -np.inf)
    scores = scores - scores.max(axis=-1, keepdims=True)
    w = np.exp(scores)
    w = w / w.sum(axis=-1, keepdims=True)
    return w @ v


def embed(ids, table, positions=None):
    x = np.asarray(table, dtype=float)[list(ids)]
    if positions is not None:
        x = x + np.asarray(positions, dtype=float)[: len(ids)]
    return x


def sentence_vector(ids, table, weights, positions=None, causal=False):
    wq, wk, wv = weights
    return self_attention(embed(ids, table, positions), wq, wk, wv, causal).mean(axis=0)


def tells_apart(ids_a, ids_b, table, weights, positions=None, causal=False):
    a = sentence_vector(ids_a, table, weights, positions, causal)
    b = sentence_vector(ids_b, table, weights, positions, causal)
    return bool(np.abs(a - b).max() > 1e-9)


def shuffled_rows_match(x, order, weights):
    wq, wk, wv = weights
    x = np.asarray(x, dtype=float)
    return bool(np.allclose(self_attention(x[order], wq, wk, wv), self_attention(x, wq, wk, wv)[order], atol=1e-9, rtol=0))

import numpy as np


def _softmax(s):
    e = np.exp(s - s.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def _attend(q, k, v, first):
    """q holds the tokens at positions first, first + 1, ...; k and v hold positions 0, 1, ..."""
    scores = q @ k.T / np.sqrt(k.shape[1])
    allowed = np.arange(k.shape[0])[None, :] <= first + np.arange(q.shape[0])[:, None]
    return _softmax(np.where(allowed, scores, -np.inf)) @ v


def attention(x, wq, wk, wv):
    return _attend(x @ wq, x @ wk, x @ wv, 0)


class Cache:
    def __init__(self, d):
        self.keys, self.values = np.zeros((0, d)), np.zeros((0, d))

    def __len__(self):
        return self.keys.shape[0]


def step(x_new, cache, wq, wk, wv):
    first = len(cache)
    cache.keys = np.vstack([cache.keys, x_new @ wk])
    cache.values = np.vstack([cache.values, x_new @ wv])
    return _attend(x_new @ wq, cache.keys, cache.values, first)


def kv_cache_bytes(layers, kv_heads, head_dim, tokens, batch=1, bytes_per_number=2):
    return 2 * layers * kv_heads * head_dim * tokens * batch * bytes_per_number


def max_tokens(free_bytes, layers, kv_heads, head_dim, bytes_per_number=2):
    return int(free_bytes // kv_cache_bytes(layers, kv_heads, head_dim, 1, 1, bytes_per_number))

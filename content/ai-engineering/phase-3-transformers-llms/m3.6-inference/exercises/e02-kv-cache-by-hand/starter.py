import numpy as np


def attention(x, wq, wk, wv):
    raise NotImplementedError


class Cache:
    def __init__(self, d):
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError


def step(x_new, cache, wq, wk, wv):
    raise NotImplementedError


def kv_cache_bytes(layers, kv_heads, head_dim, tokens, batch=1, bytes_per_number=2):
    raise NotImplementedError


def max_tokens(free_bytes, layers, kv_heads, head_dim, bytes_per_number=2):
    raise NotImplementedError

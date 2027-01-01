import numpy as np


def self_attention(x, wq, wk, wv, causal=False):
    raise NotImplementedError


def embed(ids, table, positions=None):
    raise NotImplementedError


def sentence_vector(ids, table, weights, positions=None, causal=False):
    raise NotImplementedError


def tells_apart(ids_a, ids_b, table, weights, positions=None, causal=False):
    return True


def shuffled_rows_match(x, order, weights):
    return False

import math


def hidden_size(d, multiple=8):
    return -(-8 * d // (3 * multiple)) * multiple


def block_params(d):
    return 4 * d * d + 3 * d * hidden_size(d) + 2 * d


def gpt_params(vocab, d, layers, tied=True):
    tables = vocab * d * (1 if tied else 2)
    return tables + layers * block_params(d) + d


def training_memory_mb(n, bytes_per_param=16):
    return n * bytes_per_param / 1e6


def table_share(vocab, d, layers, tied=True):
    return vocab * d * (1 if tied else 2) / gpt_params(vocab, d, layers, tied)


def first_loss(vocab):
    return math.log(vocab)

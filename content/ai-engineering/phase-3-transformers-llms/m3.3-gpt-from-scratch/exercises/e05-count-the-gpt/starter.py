import math


def hidden_size(d, multiple=8):
    raise NotImplementedError


def block_params(d):
    raise NotImplementedError


def gpt_params(vocab, d, layers, tied=True):
    raise NotImplementedError


def training_memory_mb(n, bytes_per_param=16):
    raise NotImplementedError


def table_share(vocab, d, layers, tied=True):
    raise NotImplementedError


def first_loss(vocab):
    raise NotImplementedError

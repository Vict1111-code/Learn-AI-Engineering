import math


def bytes_per_token(layers, kv_heads, head_dim, bytes_per_number=2):
    raise NotImplementedError


def reserved_waste(lengths, max_len):
    raise NotImplementedError


def blocks_needed(length, block_size):
    raise NotImplementedError


def paged_waste(lengths, block_size):
    raise NotImplementedError


def users_that_fit(free_bytes, per_token, length, block_size=None):
    raise NotImplementedError

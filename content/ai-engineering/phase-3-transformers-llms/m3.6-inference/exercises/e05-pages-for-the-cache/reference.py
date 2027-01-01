import math


def bytes_per_token(layers, kv_heads, head_dim, bytes_per_number=2):
    return 2 * layers * kv_heads * head_dim * bytes_per_number


def reserved_waste(lengths, max_len):
    if not lengths:
        raise ValueError("no requests")
    if any(n > max_len for n in lengths):
        raise ValueError("a request is longer than the reserved room")
    return 1 - sum(lengths) / (len(lengths) * max_len)


def blocks_needed(length, block_size):
    if block_size < 1:
        raise ValueError("block_size must be at least 1")
    return math.ceil(length / block_size)


def paged_waste(lengths, block_size):
    slots = sum(blocks_needed(n, block_size) for n in lengths) * block_size
    return 1 - sum(lengths) / slots if slots else 0.0


def users_that_fit(free_bytes, per_token, length, block_size=None):
    tokens = length if block_size is None else blocks_needed(length, block_size) * block_size
    return int(free_bytes // (tokens * per_token))

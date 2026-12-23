import math


def hidden_size(d, multiple=256):
    return -(-(8 * d) // (3 * multiple)) * multiple


def parameters(d, layers, vocab, tied=True):
    block = 4 * d * d + 3 * d * hidden_size(d) + 2 * d
    tables = vocab * d * (1 if tied else 2)
    return layers * block + tables + d


def training_flops(n, tokens):
    return 6 * n * tokens


def attention_flops(layers, context, d, tokens):
    return 6 * layers * context * d * tokens


def gpu_hours(flops, peak, utilization):
    if not 0 < utilization <= 1:
        raise ValueError(f"utilization must be between 0 and 1, not {utilization}")
    return flops / (peak * utilization) / 3600


def training_memory_gb(n):
    return 16 * n / 1e9


def compute_optimal(flops):
    n = math.sqrt(flops / 120)
    return n, 20 * n

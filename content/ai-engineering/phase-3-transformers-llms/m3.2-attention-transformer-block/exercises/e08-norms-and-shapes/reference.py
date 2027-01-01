import numpy as np


def layer_norm(x, gamma, beta, eps=1e-5):
    x = np.asarray(x, dtype=float)
    mean = x.mean(axis=-1, keepdims=True)
    var = x.var(axis=-1, keepdims=True)
    return (x - mean) / np.sqrt(var + eps) * gamma + beta


def rms_norm(x, weight, eps=1e-6):
    x = np.asarray(x, dtype=float)
    return x / np.sqrt((x ** 2).mean(axis=-1, keepdims=True) + eps) * weight


def pre_norm_block(x, attention, feed_forward, norm1, norm2):
    h = x + attention(norm1(x))
    return h + feed_forward(norm2(h))


def shape_trace(batch, tokens, d, heads, hidden):
    if d % heads:
        raise ValueError("d must be divisible by heads")
    head = d // heads
    return [
        ("input", (batch, tokens, d)),
        ("qkv", (batch, tokens, 3 * d)),
        ("heads", (batch, heads, tokens, head)),
        ("scores", (batch, heads, tokens, tokens)),
        ("mixed", (batch, heads, tokens, head)),
        ("merged", (batch, tokens, d)),
        ("hidden", (batch, tokens, hidden)),
        ("output", (batch, tokens, d)),
    ]


def block_parameters(d, hidden, bias=True, norm="layer"):
    if norm not in ("layer", "rms"):
        raise ValueError(f"unknown norm {norm!r}")
    attention = 4 * d * d + (4 * d if bias else 0)
    ff = 2 * d * hidden + (hidden + d if bias else 0)
    norms = 2 * (2 * d if norm == "layer" else d)
    return attention + ff + norms

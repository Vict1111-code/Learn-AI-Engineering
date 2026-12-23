import numpy as np


def angles(positions, d, base):
    if d % 2:
        raise ValueError(f"d must be even, not {d}")
    return np.asarray(positions, dtype=float)[:, None] / base ** (np.arange(0, d, 2) / d)


def sinusoidal(n, d, base=10000):
    a = angles(np.arange(n), d, base)
    out = np.empty((n, d))
    out[:, 0::2], out[:, 1::2] = np.sin(a), np.cos(a)
    return out


def rotary(x, positions, base=10000):
    a = angles(positions, x.shape[-1], base)
    cos, sin = np.cos(a), np.sin(a)
    out = np.empty(x.shape)
    out[..., 0::2] = x[..., 0::2] * cos - x[..., 1::2] * sin
    out[..., 1::2] = x[..., 0::2] * sin + x[..., 1::2] * cos
    return out


def rotary_scores(q, k, start=0):
    q = rotary(q, start + np.arange(q.shape[-2]))
    k = rotary(k, start + np.arange(k.shape[-2]))
    return q @ np.swapaxes(k, -1, -2) / np.sqrt(q.shape[-1])

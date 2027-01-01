import numpy as np


def neuron(x, w, b, activation="sigmoid"):
    z = np.asarray(x, dtype=float) @ np.asarray(w, dtype=float) + b
    if activation == "sigmoid":
        return 1 / (1 + np.exp(-z))
    if activation == "relu":
        return np.maximum(0, z)
    if activation == "identity":
        return z
    raise ValueError(f"unknown activation {activation!r}")


def gelu(z):
    z = np.asarray(z, dtype=float)
    return 0.5 * z * (1 + np.tanh(np.sqrt(2 / np.pi) * (z + 0.044715 * z ** 3)))


def dense(x, W, b):
    return np.asarray(x, dtype=float) @ W + b


def feed_forward(x, w1, b1, w2, b2):
    return dense(gelu(dense(x, w1, b1)), w2, b2)


def one_token_at_a_time(x, w1, b1, w2, b2):
    x = np.asarray(x, dtype=float)
    out = np.zeros((x.shape[0], x.shape[1], w2.shape[1]))
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            out[i, j] = feed_forward(x[i, j], w1, b1, w2, b2)
    return out


def ff_parameters(d, hidden=None):
    hidden = 4 * d if hidden is None else hidden
    return d * hidden + hidden + hidden * d + d

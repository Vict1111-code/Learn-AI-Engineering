import numpy as np


def activate(z, name):
    if name == "relu":
        return np.maximum(z, 0)
    if name == "tanh":
        return np.tanh(z)
    if name == "sigmoid":
        # exp of a non-positive number never overflows
        e = np.exp(-np.abs(z))
        return np.where(z >= 0, 1 / (1 + e), e / (1 + e))
    if name == "linear":
        return z
    raise ValueError(f"unknown activation: {name}")


def forward(X, layers, hidden="relu", output="linear"):
    a = X
    for i, (W, b) in enumerate(layers):
        a = activate(a @ W + b, output if i == len(layers) - 1 else hidden)
    return a


def count_parameters(layers):
    return int(sum(W.size + b.size for W, b in layers))


def init_layers(sizes, seed=0):
    rng = np.random.default_rng(seed)
    return [(rng.normal(0, np.sqrt(2 / n_in), (n_in, n_out)), np.zeros(n_out)) for n_in, n_out in zip(sizes, sizes[1:])]

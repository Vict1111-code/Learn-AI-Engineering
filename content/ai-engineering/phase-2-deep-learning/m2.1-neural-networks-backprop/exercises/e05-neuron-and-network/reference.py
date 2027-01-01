import numpy as np


def _activate(z, activation):
    if activation == "sigmoid":
        z = np.asarray(z, dtype=float)
        return np.exp(-np.logaddexp(0.0, -z))   # 1 / (1 + exp(-z)) without overflow
    if activation == "identity":
        return np.asarray(z, dtype=float)
    raise ValueError(f"unknown activation: {activation}")


def neuron(inputs, weights, bias, activation="sigmoid"):
    inputs = np.asarray(inputs, dtype=float)
    weights = np.asarray(weights, dtype=float)
    if inputs.shape != weights.shape:
        raise ValueError("inputs and weights must have the same length")
    z = float(inputs @ weights) + float(bias)
    return float(_activate(z, activation))


def tiny_network(inputs, hidden, output, output_activation="sigmoid"):
    h = [neuron(inputs, w, b, "sigmoid") for w, b in hidden]
    w_out, b_out = output
    return neuron(h, w_out, b_out, output_activation)


def network_rows(X, hidden, output, output_activation="sigmoid"):
    X = np.asarray(X, dtype=float)
    W = np.array([w for w, _ in hidden], dtype=float).T          # (inputs, hidden)
    b = np.array([b for _, b in hidden], dtype=float)            # (hidden,)
    H = _activate(X @ W + b, "sigmoid")                          # (rows, hidden)
    w_out, b_out = output
    z = H @ np.asarray(w_out, dtype=float) + float(b_out)
    return _activate(z, output_activation)

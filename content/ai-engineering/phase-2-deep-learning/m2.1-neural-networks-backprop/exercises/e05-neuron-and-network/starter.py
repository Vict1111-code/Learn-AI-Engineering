import numpy as np


def neuron(inputs, weights, bias, activation="sigmoid"):
    z = float(np.dot(inputs, weights))          # the bias is missing, and no activation yet
    return z


def tiny_network(inputs, hidden, output, output_activation="sigmoid"):
    raise NotImplementedError


def network_rows(X, hidden, output, output_activation="sigmoid"):
    raise NotImplementedError

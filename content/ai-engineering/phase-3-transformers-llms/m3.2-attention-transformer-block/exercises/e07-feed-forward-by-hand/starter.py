import numpy as np


def neuron(x, w, b, activation="sigmoid"):
    raise NotImplementedError


def gelu(z):
    raise NotImplementedError


def dense(x, W, b):
    raise NotImplementedError


def feed_forward(x, w1, b1, w2, b2):
    raise NotImplementedError


def one_token_at_a_time(x, w1, b1, w2, b2):
    raise NotImplementedError


def ff_parameters(d, hidden=None):
    raise NotImplementedError

import numpy as np


def layer_norm(X, gamma, beta, eps=1e-5):
    raise NotImplementedError


class BatchNorm:
    def __init__(self, features, momentum=0.1, eps=1e-5):
        raise NotImplementedError

    def forward(self, X, training):
        raise NotImplementedError


def init_std(n_in, activation):
    raise NotImplementedError

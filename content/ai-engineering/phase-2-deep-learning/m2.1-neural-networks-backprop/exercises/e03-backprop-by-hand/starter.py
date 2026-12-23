import numpy as np


def loss_and_grads(p, X, y):
    raise NotImplementedError


def numeric_grads(f, p, h=1e-5):
    raise NotImplementedError


def max_relative_error(a, b):
    raise NotImplementedError


def train(p, X, y, lr, steps):
    raise NotImplementedError

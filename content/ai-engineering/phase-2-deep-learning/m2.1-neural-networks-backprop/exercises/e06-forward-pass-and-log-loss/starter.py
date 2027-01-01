import numpy as np


def forward(X, W1, b1, w2, b2):
    raise NotImplementedError


def log_loss(y, p, eps=1e-15):
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    return float(-np.mean(y * np.log(p)))      # forgets the zeros, and does not clip


def constant_log_loss(y):
    raise NotImplementedError


def beats_constant(y, p, margin=0.0):
    raise NotImplementedError

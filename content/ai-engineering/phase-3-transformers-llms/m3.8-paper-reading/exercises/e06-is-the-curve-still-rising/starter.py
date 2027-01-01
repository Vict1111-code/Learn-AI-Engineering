import numpy as np


def fit_power_law(sizes, losses):
    """(a, b) of loss = a * size ** (-b), fitted on the logs."""
    raise NotImplementedError


def predict(a, b, size):
    raise NotImplementedError


def gain_per_doubling(a, b, size):
    raise NotImplementedError


def worth_more_data(sizes, losses, min_gain):
    raise NotImplementedError


def plateau_start(scores, tol):
    raise NotImplementedError

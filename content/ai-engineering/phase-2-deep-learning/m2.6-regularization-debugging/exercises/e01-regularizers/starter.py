import numpy as np


def dropout(x, p, training, rng):
    raise NotImplementedError


def decay_groups(shapes):
    raise NotImplementedError


def smooth_labels(y, k, eps):
    raise NotImplementedError


class EarlyStopper:
    def __init__(self, patience, min_delta=0.0):
        raise NotImplementedError

    def update(self, val_loss):
        raise NotImplementedError

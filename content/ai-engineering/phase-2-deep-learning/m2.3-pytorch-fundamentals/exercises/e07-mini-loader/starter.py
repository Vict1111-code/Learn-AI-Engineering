import numpy as np


def steps_per_epoch(n_rows, batch_size, drop_last=False):
    return n_rows // batch_size                     # always drops the tail


def total_steps(n_rows, batch_size, epochs, drop_last=False):
    raise NotImplementedError


class Loader:
    def __init__(self, X, y, batch_size, shuffle=False, seed=0, drop_last=False):
        raise NotImplementedError

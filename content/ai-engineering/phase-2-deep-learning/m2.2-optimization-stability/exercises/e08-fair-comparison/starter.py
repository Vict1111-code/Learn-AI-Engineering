import numpy as np


def mean_and_std(values):
    return float(np.mean(values)), float(np.std(values))      # divides by n, not n - 1


def pick_best(loss_sweep):
    raise NotImplementedError


def stable_range(acc_sweep, within=0.01):
    raise NotImplementedError


def verdict(a, b, name_a="A", name_b="B"):
    raise NotImplementedError

import numpy as np


def disagreements(y, pred_a, pred_b):
    raise NotImplementedError


def paired_bootstrap_diff(y, pred_a, pred_b, metric, n_boot=1000, alpha=0.05, seed=0):
    raise NotImplementedError


def verdict(lo, hi):
    return "no clear winner"

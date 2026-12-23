import numpy as np


def bootstrap_ci(y_true, y_pred, metric, n_boot=1000, alpha=0.05, seed=0):
    raise NotImplementedError


def slice_report(y_true, y_pred, groups):
    raise NotImplementedError


def worst_slice(report, min_n=1):
    raise NotImplementedError

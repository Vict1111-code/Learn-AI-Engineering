import numpy as np


def fit_encoding(cats, y, smoothing=10.0):
    raise NotImplementedError


def apply_encoding(cats, mapping, global_mean):
    raise NotImplementedError


def out_of_fold_encoding(cats, y, folds, smoothing=10.0):
    raise NotImplementedError

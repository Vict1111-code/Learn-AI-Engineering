import numpy as np


def ordered_split(n, test_frac):
    raise NotImplementedError


def class_shares(y, train_idx, test_idx):
    raise NotImplementedError


def max_share_gap(y, train_idx, test_idx):
    raise NotImplementedError


def is_representative(y, train_idx, test_idx, tol=0.05):
    raise NotImplementedError

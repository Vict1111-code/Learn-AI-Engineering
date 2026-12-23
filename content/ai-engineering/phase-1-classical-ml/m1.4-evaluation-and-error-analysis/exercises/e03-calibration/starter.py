import numpy as np


def brier_score(y_true, p):
    raise NotImplementedError


def reliability_bins(y_true, p, n_bins=10):
    raise NotImplementedError


def expected_calibration_error(y_true, p, n_bins=10):
    raise NotImplementedError

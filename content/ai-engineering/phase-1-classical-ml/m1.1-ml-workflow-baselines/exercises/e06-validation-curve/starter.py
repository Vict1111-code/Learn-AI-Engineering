import numpy as np
from numpy.polynomial import Polynomial


def validation_curve(x_tr, y_tr, x_va, y_va, degrees):
    raise NotImplementedError


def learning_curve(x_tr, y_tr, x_va, y_va, degree, sizes):
    raise NotImplementedError


def pick_degree(curve, tol=0.0):
    raise NotImplementedError


def diagnose(train_mse, val_mse, target_mse, gap_tol):
    return "good"

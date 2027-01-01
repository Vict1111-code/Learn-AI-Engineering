import numpy as np


def predict_probability(coefs, x):
    coef, intercept = coefs
    return 1 / (1 + np.exp(-(coef * np.asarray(x, dtype=float))))


def predict_class(coefs, x, threshold=0.5):
    raise NotImplementedError


def boundary_1d(coefs, threshold=0.5):
    raise NotImplementedError


def boundary_x2(w, x1, threshold=0.5):
    raise NotImplementedError

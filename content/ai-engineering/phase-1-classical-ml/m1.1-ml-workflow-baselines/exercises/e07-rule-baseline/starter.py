import numpy as np


def rule_predict(x, threshold):
    return np.zeros(len(x), dtype=int)


def evaluate_rule(x, y, threshold):
    raise NotImplementedError


def fit_rule(x_train, y_train):
    raise NotImplementedError

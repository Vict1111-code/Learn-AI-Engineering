import numpy as np


def fit_power_law(sizes, losses):
    sizes, losses = np.asarray(sizes, float), np.asarray(losses, float)
    if len(sizes) < 2 or len(sizes) != len(losses) or (sizes <= 0).any() or (losses <= 0).any():
        raise ValueError("need at least two points with positive sizes and losses")
    slope, intercept = np.polyfit(np.log(sizes), np.log(losses), 1)
    return float(np.exp(intercept)), float(-slope)


def predict(a, b, size):
    return a * size ** (-b)


def gain_per_doubling(a, b, size):
    return predict(a, b, size) - predict(a, b, 2 * size)


def worth_more_data(sizes, losses, min_gain):
    a, b = fit_power_law(sizes, losses)
    return gain_per_doubling(a, b, max(sizes)) > min_gain


def plateau_start(scores, tol):
    for i in range(len(scores)):
        if max(scores[i:]) - scores[i] <= tol:
            return i
    raise ValueError("no scores")

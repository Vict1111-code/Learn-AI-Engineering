import numpy as np


def fit_stump(x, r):
    raise NotImplementedError


def fit_boosted(x, y, n_rounds: int, lr: float) -> dict:
    raise NotImplementedError


def predict_boosted(model: dict, x):
    raise NotImplementedError

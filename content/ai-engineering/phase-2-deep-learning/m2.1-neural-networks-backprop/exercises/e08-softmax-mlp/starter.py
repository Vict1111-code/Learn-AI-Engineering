import numpy as np


def init_params(d, h, k, seed=0):
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, 1, (d, h)), "b1": np.zeros(h),
            "W2": rng.normal(0, 1, (h, k)), "b2": np.zeros(k)}      # wrong scale


def loss_and_grads(p, X, y):
    raise NotImplementedError


def train(p, X, y, lr, steps):
    raise NotImplementedError


def predict(p, X):
    raise NotImplementedError

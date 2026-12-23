import numpy as np


def sigmoid(z):
    raise NotImplementedError


def log_loss(y, p, eps: float = 1e-12) -> float:
    raise NotImplementedError


def predict_proba(w, X):
    raise NotImplementedError


def logistic_fit(X, y, lr: float = 0.5, steps: int = 3000, l2: float = 0.0):
    raise NotImplementedError

import numpy as np


def loss_curve(X, y, lr, steps):
    raise NotImplementedError


def verdict(curve, steps):
    raise NotImplementedError


def sweep(X, y, lrs, steps):
    raise NotImplementedError


def best_lr(results):
    raise NotImplementedError


def largest_stable_lr(X):
    raise NotImplementedError

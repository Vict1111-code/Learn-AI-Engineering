import numpy as np


def kmeanspp_init(X, k, seed):
    raise NotImplementedError


def assign(X, centers):
    raise NotImplementedError


def update_centers(X, labels, centers):
    raise NotImplementedError


def inertia(X, labels, centers):
    raise NotImplementedError


def kmeans(X, k, seed=0, max_iter=100):
    raise NotImplementedError

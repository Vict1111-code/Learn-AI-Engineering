import numpy as np


def pca_fit(X, n_components):
    raise NotImplementedError


def pca_transform(X, mean, components):
    raise NotImplementedError


def pca_inverse(Z, mean, components):
    raise NotImplementedError


def reconstruction_error(X, n_components):
    raise NotImplementedError

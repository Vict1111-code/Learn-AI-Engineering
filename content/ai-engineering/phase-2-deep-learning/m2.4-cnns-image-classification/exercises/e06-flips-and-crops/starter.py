import numpy as np


def hflip(X):
    X = np.asarray(X)
    return X[:, ::-1, :]                     # this turns the images upside down


def pad_and_crop(X, pad, offsets):
    raise NotImplementedError


def random_offsets(n, pad, seed):
    raise NotImplementedError


def augment(X, pad, seed, flip=True):
    raise NotImplementedError

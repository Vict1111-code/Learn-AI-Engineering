import numpy as np


def confusion(y, P):
    raise NotImplementedError


def per_class(C):
    raise NotImplementedError


def top_confusions(C, names, n):
    raise NotImplementedError


def worst_failures(y, P, n):
    raise NotImplementedError


def accept_rate(y, P, threshold):
    raise NotImplementedError

import math


def train_flops(N, D):
    raise NotImplementedError


def tokens_per_parameter(N, D):
    raise NotImplementedError


def compute_optimal(C, tokens_per_param=20):
    raise NotImplementedError


def growth(compute_factor, exponent):
    raise NotImplementedError


def undertrained(N, D, tokens_per_param=20):
    raise NotImplementedError

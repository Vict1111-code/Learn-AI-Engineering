import math


def train_flops(N, D):
    return 6 * N * D


def tokens_per_parameter(N, D):
    return D / N


def compute_optimal(C, tokens_per_param=20):
    N = math.sqrt(C / (6 * tokens_per_param))
    return N, tokens_per_param * N


def growth(compute_factor, exponent):
    return compute_factor ** exponent


def undertrained(N, D, tokens_per_param=20):
    return D < tokens_per_param * N

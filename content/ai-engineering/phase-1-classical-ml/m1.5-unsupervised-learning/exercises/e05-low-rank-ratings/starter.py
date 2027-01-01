import numpy as np


def fill_with_user_means(R):
    raise NotImplementedError


def low_rank(R, rank):
    raise NotImplementedError


def rmse_on(triples, P):
    raise NotImplementedError


def recommend(R, P, user, n):
    return list(range(n))          # placeholder: the first n films, rated or not

import numpy as np


def kfold_indices(n: int, k: int, seed: int):
    raise NotImplementedError


def cross_validate(evaluate, n: int, k: int, seed: int) -> dict:
    raise NotImplementedError

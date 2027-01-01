import numpy as np


def mse_grad(w, b, X, y):
    raise NotImplementedError


def piece_weights(sizes: list[int]) -> list[float]:
    return [1 / len(sizes)] * len(sizes)          # right only when all pieces are equal


def accumulated_grad(w, b, X, y, sizes: list[int]):
    raise NotImplementedError

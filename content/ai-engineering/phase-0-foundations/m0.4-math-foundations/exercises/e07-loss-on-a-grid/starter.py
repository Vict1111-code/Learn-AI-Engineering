import numpy as np


def mse(a: float, b: float, x: np.ndarray, y: np.ndarray) -> float:
    raise NotImplementedError


def mse_grid(x, y, a_values, b_values) -> np.ndarray:
    raise NotImplementedError


def best_on_grid(x, y, a_values, b_values) -> tuple:
    raise NotImplementedError

import numpy as np


def _xy(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 1 or x.shape != y.shape:
        raise ValueError(f"x {x.shape} and y {y.shape} must be 1-D and the same length")
    return x, y


def mse(a: float, b: float, x: np.ndarray, y: np.ndarray) -> float:
    x, y = _xy(x, y)
    return float(np.mean((a * x + b - y) ** 2))


def mse_grid(x, y, a_values, b_values) -> np.ndarray:
    x, y = _xy(x, y)
    a = np.asarray(a_values, dtype=float)[:, None, None]
    b = np.asarray(b_values, dtype=float)[None, :, None]
    return ((a * x[None, None, :] + b - y[None, None, :]) ** 2).mean(axis=2)


def best_on_grid(x, y, a_values, b_values) -> tuple:
    grid = mse_grid(x, y, a_values, b_values)
    i, j = np.unravel_index(np.argmin(grid), grid.shape)
    return float(np.asarray(a_values)[i]), float(np.asarray(b_values)[j]), float(grid[i, j])

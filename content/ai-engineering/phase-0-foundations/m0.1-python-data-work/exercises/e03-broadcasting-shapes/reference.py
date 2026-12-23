import numpy as np


def center_rows(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a, dtype="float64")
    return a - a.mean(axis=1, keepdims=True)


def convert_prices(prices: np.ndarray, rates: np.ndarray) -> np.ndarray:
    return np.asarray(prices)[:, np.newaxis] * np.asarray(rates)[np.newaxis, :]


def pairwise_diff(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x)
    return x[:, np.newaxis] - x[np.newaxis, :]

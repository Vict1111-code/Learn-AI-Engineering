import numpy as np


def add_vat(prices: np.ndarray, rate: float = 0.075) -> np.ndarray:
    return np.round(np.asarray(prices, dtype="float64") * (1 + rate))

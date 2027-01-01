import math

import numpy as np


def backprop_norms(Wh: np.ndarray, H: np.ndarray, g: np.ndarray) -> list[float]:
    """Norms of the gradient for h_{T-1}, h_{T-2}, ..., h_0."""
    raise NotImplementedError


def steps_until_faded(norms: list[float], fraction: float = 0.01) -> int | None:
    raise NotImplementedError


def cell_memory(forget: float, steps: int) -> float:
    raise NotImplementedError


def forget_gate(bias: float) -> float:
    return 0.5

import math

import numpy as np


def backprop_norms(Wh: np.ndarray, H: np.ndarray, g: np.ndarray) -> list[float]:
    """Norms of the gradient for h_{T-1}, h_{T-2}, ..., h_0."""
    grad = np.asarray(g, dtype=float)
    norms = []
    for t in range(len(H) - 1, -1, -1):
        norms.append(float(np.linalg.norm(grad)))
        grad = (grad * (1 - H[t] ** 2)) @ Wh.T
    return norms


def steps_until_faded(norms: list[float], fraction: float = 0.01) -> int | None:
    for k, n in enumerate(norms):
        if n < fraction * norms[0]:
            return k
    return None


def cell_memory(forget: float, steps: int) -> float:
    return forget ** steps


def forget_gate(bias: float) -> float:
    return 1 / (1 + math.exp(-bias))

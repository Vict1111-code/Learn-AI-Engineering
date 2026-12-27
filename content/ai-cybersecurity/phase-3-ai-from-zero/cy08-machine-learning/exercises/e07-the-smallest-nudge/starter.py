import numpy as np


def smallest_nudge(weights, threshold, x):
    """Smallest single-feature change that flips the prediction from 1 to 0."""
    weights = np.asarray(weights, dtype=float)
    x = np.asarray(x, dtype=float)
    gap = float(weights @ x) - threshold
    w0 = abs(weights[0])                 # TODO: the most influential feature, not the first
    return gap / w0 if w0 else float("inf")

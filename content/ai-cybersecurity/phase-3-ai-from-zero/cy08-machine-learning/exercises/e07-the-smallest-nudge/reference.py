import numpy as np


def smallest_nudge(weights, threshold, x):
    """Smallest single-feature change that flips the prediction from 1 to 0."""
    weights = np.asarray(weights, dtype=float)
    x = np.asarray(x, dtype=float)
    gap = float(weights @ x) - threshold
    strongest = float(np.max(np.abs(weights)))
    return gap / strongest if strongest else float("inf")

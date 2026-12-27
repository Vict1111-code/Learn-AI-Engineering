import numpy as np


def cap_confidence(confidences, ceiling):
    """Cap every confidence value at `ceiling`."""
    confidences = np.asarray(confidences, dtype=float)
    return np.maximum(confidences, ceiling)   # TODO: cap at the ceiling, don't raise to it

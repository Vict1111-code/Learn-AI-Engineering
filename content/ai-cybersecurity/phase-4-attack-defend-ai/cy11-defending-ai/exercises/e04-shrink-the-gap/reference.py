import numpy as np


def cap_confidence(confidences, ceiling):
    """Cap every confidence value at `ceiling`."""
    confidences = np.asarray(confidences, dtype=float)
    return np.minimum(confidences, ceiling)

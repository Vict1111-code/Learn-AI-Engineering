import numpy as np


def poison_flags(batch, reference_centre, threshold):
    """True where a row is farther than `threshold` from the trusted centre."""
    batch = np.asarray(batch, dtype=float)
    reference_centre = np.asarray(reference_centre, dtype=float)
    return np.linalg.norm(batch - reference_centre, axis=1) > threshold

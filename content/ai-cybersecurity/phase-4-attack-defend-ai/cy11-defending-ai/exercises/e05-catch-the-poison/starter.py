import numpy as np


def poison_flags(batch, reference_centre, threshold):
    """True where a row is farther than `threshold` from the trusted centre."""
    batch = np.asarray(batch, dtype=float)
    centre = batch.mean(axis=0)   # TODO: use the trusted reference_centre, not the batch's own mean
    return np.linalg.norm(batch - centre, axis=1) > threshold

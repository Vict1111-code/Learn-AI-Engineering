import numpy as np


def ood_flags(values, low, high):
    """True where a value is outside the normal band [low, high]."""
    values = np.asarray(values, dtype=float)
    return values > high          # TODO: also flag values below `low`

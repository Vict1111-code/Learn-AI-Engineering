import numpy as np


def poisoned_centre(clean, poison_point, n_poison):
    """Mean of the clean points plus n_poison copies of the poison point."""
    clean = np.asarray(clean, dtype=float)
    poison_point = np.asarray(poison_point, dtype=float)
    total = clean.sum(axis=0) + n_poison * poison_point
    return total / (len(clean) + n_poison)

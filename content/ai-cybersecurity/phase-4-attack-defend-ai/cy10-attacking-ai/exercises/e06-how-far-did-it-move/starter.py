import numpy as np


def poisoned_centre(clean, poison_point, n_poison):
    """Mean of the clean points plus n_poison copies of the poison point."""
    clean = np.asarray(clean, dtype=float)
    poison_point = np.asarray(poison_point, dtype=float)
    data = np.vstack([clean, poison_point])          # TODO: add n_poison copies, not one
    return data.mean(axis=0)

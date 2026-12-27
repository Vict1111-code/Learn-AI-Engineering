import numpy as np


def attack_success_rate(weights, threshold, X, budget):
    """Fraction of rows flippable within `budget` by a single-feature change."""
    weights = np.asarray(weights, dtype=float)
    scores = X @ weights
    flip = scores - threshold                      # TODO: divide by the strongest weight
    return float(np.mean(flip <= budget))

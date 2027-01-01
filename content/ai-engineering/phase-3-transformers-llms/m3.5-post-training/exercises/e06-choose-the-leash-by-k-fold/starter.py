import numpy as np


def make_preferences(pairs, seed, noise_features=8):
    """Given. Invented comparisons. Features: [helpfulness, length, then useless noise].
    The raters follow helpfulness, and like length a little."""
    rng = np.random.default_rng(seed)
    a, b = rng.normal(size=(2, pairs, 2 + noise_features))
    taste = (a[:, 0] - b[:, 0]) * 1.5 + (a[:, 1] - b[:, 1]) * 0.4
    a_wins = rng.random(pairs) < 1 / (1 + np.exp(-taste))
    good = np.where(a_wins[:, None], a, b)
    bad = np.where(a_wins[:, None], b, a)
    return good, bad


def fit_reward_model(good, bad, l2, steps=300, lr=0.2):
    """Given. A linear Bradley-Terry reward r = features @ w, fitted as in E03."""
    diff = np.asarray(good, float) - bad
    w = np.zeros(diff.shape[1])
    for _ in range(steps):
        p = np.exp(-np.logaddexp(0, -(diff @ w)))
        w -= lr * (-(1 - p) @ diff / len(diff) + 2 * l2 * w)
    return w


def kfold_indices(n, k):
    """k pairs (train, test) of index lists; the test blocks are consecutive."""
    raise NotImplementedError


def cross_val_accuracy(good, bad, l2, k=5):
    raise NotImplementedError


def choose_l2(good, bad, grid, k=5):
    """(best, means): the l2 with the highest mean accuracy; the largest one on a tie."""
    raise NotImplementedError

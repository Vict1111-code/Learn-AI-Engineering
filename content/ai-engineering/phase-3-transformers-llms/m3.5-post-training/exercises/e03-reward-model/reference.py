import numpy as np


def make_preferences(pairs, seed, length_bias=0.4):
    """Given. Invented comparisons. Features: [helpfulness, length], both roughly standard normal.
    The raters follow helpfulness, and also like length a little (length_bias)."""
    rng = np.random.default_rng(seed)
    a, b = rng.normal(size=(2, pairs, 2))
    taste = (a[:, 0] - b[:, 0]) * 1.5 + (a[:, 1] - b[:, 1]) * length_bias
    a_wins = rng.random(pairs) < 1 / (1 + np.exp(-taste))
    good = np.where(a_wins[:, None], a, b)
    bad = np.where(a_wins[:, None], b, a)
    return good, bad


def preference_probability(r_a, r_b):
    d = np.asarray(r_a, float) - r_b
    return np.where(d >= 0, 1 / (1 + np.exp(-np.abs(d))), np.exp(-np.abs(d)) / (1 + np.exp(-np.abs(d))))


def fit_reward_model(good, bad, steps=2000, lr=0.5, l2=1e-3):
    diff = good - bad
    w = np.zeros(good.shape[1])
    for _ in range(steps):
        p = preference_probability(diff @ w, 0.0)
        w -= lr * (-(1 - p) @ diff / len(diff) + 2 * l2 * w)
    return w


def accuracy(w, good, bad):
    return float(((good - bad) @ w > 0).mean())


def agreement(a, b):
    return float((np.asarray(a) == np.asarray(b)).mean())


def best_of_n(rewards):
    return np.argmax(rewards, axis=1)

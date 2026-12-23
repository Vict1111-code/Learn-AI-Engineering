import warnings

import numpy as np
import pytest
from solution import accuracy, agreement, best_of_n, fit_reward_model, make_preferences, preference_probability


def test_preference_probability():
    assert preference_probability(1.0, 1.0) == pytest.approx(0.5)
    assert preference_probability(2.0, 0.0) == pytest.approx(1 / (1 + np.exp(-2)))
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert preference_probability(np.array([1000.0, -1000.0]), 0.0) == pytest.approx([1.0, 0.0])


def test_fit_recovers_the_taste_of_the_raters():
    good, bad = make_preferences(20000, seed=0)
    w = fit_reward_model(good, bad)
    assert w[0] == pytest.approx(1.5, abs=0.15) and w[1] == pytest.approx(0.4, abs=0.1)


def test_accuracy_on_new_pairs():
    w = fit_reward_model(*make_preferences(3000, seed=1))
    acc = accuracy(w, *make_preferences(3000, seed=2))
    assert 0.7 < acc < 0.85, "people are noisy, so no reward model gets near 100%"
    assert accuracy(np.array([0.0, 0.0]), *make_preferences(100, 3)) == 0


def test_agreement():
    assert agreement([1, 0, 1, 1], [1, 1, 1, 0]) == 0.5 and agreement([0], [0]) == 1.0


def test_best_of_n():
    assert best_of_n(np.array([[0.1, 0.9, 0.3], [5.0, -1.0, 4.9]])).tolist() == [1, 0]


def test_reward_hacking():
    w = fit_reward_model(*make_preferences(3000, seed=4))
    rng = np.random.default_rng(5)
    answers = rng.normal(size=(500, 64, 2))
    pick = best_of_n(answers @ w)
    chosen = answers[np.arange(500), pick]
    honest = answers[np.arange(500), best_of_n(answers[..., 0])]
    assert chosen[:, 1].mean() > honest[:, 1].mean() + 0.5, "the reward model prefers long answers"
    assert chosen[:, 0].mean() < honest[:, 0].mean(), "and pays for it with helpfulness"
    assert chosen[:, 0].mean() > 1.5, "it still helps a lot compared with a random answer"

import warnings

import numpy as np
import pytest
from solution import entropy, sample, softmax, top_k, top_p

SCORES = np.log(np.array([0.5, 0.2, 0.15, 0.1, 0.05]))


def test_softmax():
    assert softmax(SCORES) == pytest.approx([0.5, 0.2, 0.15, 0.1, 0.05])
    hot, cold = softmax(SCORES, 2.0), softmax(SCORES, 0.5)
    assert hot[0] < 0.5 < cold[0] and hot.sum() == pytest.approx(1) and cold.sum() == pytest.approx(1)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert softmax(np.array([1000.0, 999.0, -np.inf])) == pytest.approx([1 / (1 + np.e ** -1), 1 / (1 + np.e), 0])
    for bad in (0, -1):
        with pytest.raises(ValueError):
            softmax(SCORES, bad)


def test_top_k():
    got = top_k(SCORES, 2)
    assert np.isfinite(got).tolist() == [True, True, False, False, False] and got[0] == SCORES[0]
    assert np.isfinite(top_k(np.array([3.0, 1.0, 1.0, 0.0]), 2)).tolist() == [True, True, True, False]
    assert np.array_equal(top_k(SCORES, 99), SCORES)
    before = SCORES.copy()
    top_k(SCORES, 1)
    assert np.array_equal(SCORES, before)
    with pytest.raises(ValueError):
        top_k(SCORES, 0)


def test_top_p():
    assert np.isfinite(top_p(SCORES, 0.45)).tolist() == [True, False, False, False, False]
    assert np.isfinite(top_p(SCORES, 0.6)).tolist() == [True, True, False, False, False]
    assert np.isfinite(top_p(SCORES, 0.8)).tolist() == [True, True, True, False, False]
    assert np.isfinite(top_p(SCORES, 1.0)).all()
    assert np.isfinite(top_p(np.array([10.0, 0.0, 0.0]), 0.01)).tolist() == [True, False, False]
    for bad in (0, 1.5, -0.2):
        with pytest.raises(ValueError):
            top_p(SCORES, bad)


def test_top_p_adapts_and_top_k_does_not():
    sure = np.log(np.r_[0.95, np.full(99, 0.05 / 99)]) - np.arange(100) * 1e-9
    unsure = -np.arange(100) * 1e-9                  # almost equal, but no ties
    assert np.isfinite(top_p(sure, 0.9)).sum() == 1 and np.isfinite(top_p(unsure, 0.895)).sum() == 90
    assert np.isfinite(top_k(sure, 40)).sum() == np.isfinite(top_k(unsure, 40)).sum() == 40


def test_greedy():
    assert sample(SCORES, None, temperature=0) == 0
    assert sample(np.array([1.0, 3.0, 3.0]), None, temperature=0) == 1


def frequencies(n=20000, **kw):
    rng = np.random.default_rng(0)
    return np.bincount([sample(SCORES, rng, **kw) for _ in range(n)], minlength=5) / n


def test_sampling_follows_the_probabilities():
    assert frequencies() == pytest.approx([0.5, 0.2, 0.15, 0.1, 0.05], abs=0.015)
    assert frequencies(k=2) == pytest.approx([5 / 7, 2 / 7, 0, 0, 0], abs=0.015)
    assert frequencies(p=0.8) == pytest.approx([0.5 / 0.85, 0.2 / 0.85, 0.15 / 0.85, 0, 0], abs=0.015)


def test_temperature_comes_before_top_p():
    # At temperature 0.5 the top token has 0.5²/Σ ≈ 0.71 of the mass, so p = 0.7 keeps it alone.
    assert frequencies(n=2000, temperature=0.5, p=0.7)[0] == 1.0


def test_sampling_is_repeatable():
    a = [sample(SCORES, np.random.default_rng(3)) for _ in range(5)]
    b = [sample(SCORES, np.random.default_rng(3)) for _ in range(5)]
    assert a == b


def test_entropy():
    assert entropy(np.zeros(8)) == pytest.approx(np.log(8))
    assert entropy(np.array([0.0, -np.inf, -np.inf])) == 0
    assert entropy(SCORES) == pytest.approx(-(np.exp(SCORES) * SCORES).sum())

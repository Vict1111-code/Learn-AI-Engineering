import math

import numpy as np
import pytest
from solution import fit_power_law, gain_per_doubling, plateau_start, predict, worth_more_data

SIZES = [1e6, 4e6, 1.6e7, 6.4e7, 2.56e8]


def test_an_exact_law_is_found_again():
    losses = [5.0 * s ** -0.08 for s in SIZES]
    a, b = fit_power_law(SIZES, losses)
    assert a == pytest.approx(5.0, rel=1e-6) and b == pytest.approx(0.08, rel=1e-6)
    assert type(a) is float and type(b) is float


def test_predict_and_doubling():
    assert predict(5.0, 0.08, 1e6) == pytest.approx(5.0 * 1e6 ** -0.08)
    assert gain_per_doubling(5.0, 0.08, 1e6) == pytest.approx(predict(5.0, 0.08, 1e6) * (1 - 2 ** -0.08))
    assert gain_per_doubling(5.0, 0.08, 1e9) < gain_per_doubling(5.0, 0.08, 1e6), "each doubling buys less"


def test_noisy_points():
    rng = np.random.default_rng(0)
    losses = [5.0 * s ** -0.08 * math.exp(e) for s, e in zip(SIZES, rng.normal(0, 0.01, len(SIZES)))]
    a, b = fit_power_law(SIZES, losses)
    assert b == pytest.approx(0.08, abs=0.01)


def test_worth_more_data():
    losses = [5.0 * s ** -0.08 for s in SIZES]
    gain = gain_per_doubling(5.0, 0.08, 2.56e8)
    assert worth_more_data(SIZES, losses, min_gain=gain / 2)
    assert not worth_more_data(SIZES, losses, min_gain=gain * 2)


def test_bad_points():
    for sizes, losses in [([1e6], [3.0]), ([1e6, 0], [3.0, 2.0]), ([1e6, 2e6], [3.0, -1.0])]:
        with pytest.raises(ValueError):
            fit_power_law(sizes, losses)


def test_plateau():
    scores = [0.61, 0.70, 0.76, 0.79, 0.800, 0.803, 0.801, 0.804]
    assert plateau_start(scores, 0.01) == 4
    assert plateau_start(scores, 0.0) == 7
    assert plateau_start(scores, 0.2) == 0
    assert plateau_start([0.5], 0.0) == 0

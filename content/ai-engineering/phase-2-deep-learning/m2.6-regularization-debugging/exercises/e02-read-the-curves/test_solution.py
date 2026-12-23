import warnings

import numpy as np
import pytest
from solution import best_epoch, dead_share, diagnose, update_ratio

nan, inf = float("nan"), float("inf")


@pytest.mark.parametrize("name, train, val", [
    ("healthy", [2.0, 1.0, 0.6, 0.5, 0.495], [2.1, 1.1, 0.7, 0.62, 0.618]),
    ("nan", [2.0, 1.0, nan, nan, nan], [2.1, 1.1, 1.0, 1.0, 1.0]),
    ("nan", [2.0, 1.0, 0.9, 0.8, 0.7], [2.1, 1.1, 1.0, 1.0, inf]),
    ("exploding", [2.0, 5.0, 40.0, 900.0, 5e4], [2.1, 6.0, 50.0, 1e3, 6e4]),
    ("flat", [2.31, 2.30, 2.31, 2.30, 2.30], [2.31, 2.31, 2.30, 2.31, 2.30]),
    ("unstable", [2.0, 1.0, 1.5, 0.8, 1.4], [2.0, 1.1, 1.6, 0.9, 1.5]),
    ("overfitting", [2.0, 1.0, 0.5, 0.2, 0.05], [2.1, 1.2, 0.9, 1.0, 1.4]),
    ("suspicious", [2.0, 1.5, 1.2, 1.1, 1.095], [1.0, 0.6, 0.45, 0.4, 0.398]),
    ("not finished", [2.0, 1.8, 1.6, 1.4, 1.2], [2.1, 1.9, 1.7, 1.5, 1.3]),
])
def test_diagnose(name, train, val):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert diagnose(train, val, 10) == name


def test_flat_depends_on_the_number_of_classes():
    t, v = [0.72, 0.70, 0.695, 0.694, 0.693], [0.72, 0.70, 0.695, 0.694, 0.694]
    assert diagnose(t, v, 2) == "flat" and diagnose(t, v, 10) == "healthy"


def test_a_rising_validation_loss_with_a_rising_training_loss_is_not_overfitting():
    assert diagnose([2.0, 1.0, 0.5, 0.55, 0.6], [2.1, 1.1, 0.6, 0.68, 0.75], 10) != "overfitting"


def test_best_epoch():
    assert best_epoch([1.0, 0.5, nan, 0.5, 0.7]) == 1
    with pytest.raises(ValueError):
        best_epoch([nan, nan])


def test_dead_share():
    assert dead_share(np.array([[0, 1.0, 0, 0], [0, 0, 2.0, 0]])) == 0.5


def test_update_ratio():
    assert update_ratio(np.array([[3.0, 4.0]]), np.array([[3.0, 4.005]])) == pytest.approx(0.001)

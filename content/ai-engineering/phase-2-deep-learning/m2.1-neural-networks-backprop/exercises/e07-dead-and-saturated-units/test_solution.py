import numpy as np
import pytest
from solution import dead_relu_units, health_report, mean_slope, saturated_share

X = np.array([[1.0, 2.0], [-1.0, 0.5], [0.0, -3.0]])
# unit 0 alive, unit 1 dead (always <= 0), unit 2 dead only on some rows, unit 3 exactly 0 everywhere
W = np.array([[1.0, -1.0, 1.0, 0.0],
              [0.0, 0.0, 1.0, 0.0]])
b = np.array([0.5, -2.0, 0.0, 0.0])


def test_dead_units_are_dead_on_every_row():
    assert dead_relu_units(X, W, b) == [1, 3]
    assert all(isinstance(j, int) for j in dead_relu_units(X, W, b))


def test_no_dead_units():
    assert dead_relu_units(X, np.eye(2), np.array([10.0, 10.0])) == []


def test_saturated_share():
    Wt = np.array([[5.0, 0.1], [0.0, 0.1]])
    bt = np.array([0.0, 0.0])
    share = saturated_share(X, Wt, bt)
    # unit 0: tanh(5), tanh(-5), tanh(0) -> two of three saturated; unit 1 never
    assert share == pytest.approx([2 / 3, 0.0])
    assert saturated_share(X, Wt, bt, threshold=0.9999999) == pytest.approx([0.0, 0.0])


def test_mean_slope_relu_and_tanh():
    Z = X @ W + b
    assert mean_slope(X, W, b, "relu") == pytest.approx(np.mean(Z > 0))
    assert mean_slope(X, W, b, "tanh") == pytest.approx(np.mean(1 - np.tanh(Z) ** 2))
    assert isinstance(mean_slope(X, W, b, "relu"), float)
    with pytest.raises(ValueError):
        mean_slope(X, W, b, "swish")


def test_negative_biases_kill_most_units():
    rng = np.random.default_rng(0)
    Xn = rng.normal(size=(256, 20))
    Wn = rng.normal(scale=np.sqrt(2 / 20), size=(20, 64))
    good = health_report(Xn, Wn, np.zeros(64))
    bad = health_report(Xn, Wn, np.full(64, -5.0))
    assert good["units"] == 64 and good["dead"] == 0 and good["dead_share"] == 0.0
    assert bad["dead"] > 40
    assert bad["dead_share"] == pytest.approx(bad["dead"] / 64)

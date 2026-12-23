import warnings

import numpy as np
import pytest
from solution import best_lr, largest_stable_lr, loss_curve, sweep, verdict

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 3)) * [1.0, 2.0, 0.7]
Y = X @ [1.0, -0.5, 2.0] + rng.normal(0, 0.3, 200)


@pytest.fixture(autouse=True)
def warnings_are_errors():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        yield


def test_curve_on_paper():
    # one point, x=1, y=2: loss (w-2)^2, and lr 0.25 halves the distance each step
    assert loss_curve(np.array([[1.0]]), np.array([2.0]), 0.25, 3) == pytest.approx([4, 1, 0.25, 0.0625])


def test_curve_length_and_early_stop():
    assert len(loss_curve(X, Y, 0.01, 50)) == 51
    curve = loss_curve(X, Y, 5.0, 5000)
    assert len(curve) < 20 and curve[-1] > 1000 * curve[0]


def test_verdicts_from_hand_made_curves():
    assert verdict([10, 100, 20000], 10) == "diverged"
    assert verdict([1.0] * 10 + [1.5], 10) == "diverged"
    assert verdict([10, 5, 6, 4, 5, 3, 4, 2, 3, 1, 2], 10) == "unstable"
    assert verdict([10 - 0.5 * i for i in range(11)], 10) == "too slow"
    assert verdict([10, 3, 1.5, 1.2, 1.1, 1.05, 1.02, 1.01, 1.002, 1.001, 1.0], 10) == "good"


def test_one_bump_is_allowed():
    assert verdict([10, 3, 1.5, 1.6, 1.1, 1.05, 1.02, 1.01, 1.002, 1.001, 1.0], 10) == "good"


def test_nan_is_a_divergence():
    assert verdict([1.0, float("nan")], 1) == "diverged"


def test_the_sweep_finds_all_regions():
    top = largest_stable_lr(X)
    r = sweep(X, Y, [top * 0.001, top * 0.5, top * 1.2], 100)
    assert [w for _, w in r.values()] == ["too slow", "good", "diverged"]
    assert best_lr(r) == top * 0.5


def test_stability_limit_is_exact():
    top = largest_stable_lr(X)
    assert verdict(loss_curve(X, Y, top * 0.98, 400), 400) != "diverged"
    assert verdict(loss_curve(X, Y, top * 1.02, 400), 400) == "diverged"


def test_best_ignores_diverged_runs():
    assert best_lr({0.1: (3.0, "too slow"), 1.0: (2.0, "good"), 9.0: (0.5, "diverged")}) == 1.0
    with pytest.raises(ValueError):
        best_lr({1.0: (9e9, "diverged")})

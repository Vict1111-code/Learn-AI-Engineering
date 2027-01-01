import warnings

import numpy as np
import pytest
from solution import best_rate, diagnose, gd_history

X = np.array([1.0, 2.0, 3.0, 4.0])
Y = 2 * X + 1


def test_history_length_and_first_value():
    h = gd_history(X, Y, 0.01, 5)
    assert len(h) == 6
    assert h[0] == pytest.approx(np.mean(Y ** 2))
    assert all(type(v) is float for v in h)


def test_one_step_by_hand():
    # from w = b = 0: err = -y, dw = 2*mean(-y*x) = -35, db = 2*mean(-y) = -12
    h = gd_history(X, Y, 0.01, 1)
    w, b = 0.35, 0.12
    assert h[1] == pytest.approx(np.mean((w * X + b - Y) ** 2))


def test_a_good_rate_converges_and_a_big_one_diverges_quietly():
    assert diagnose(gd_history(X, Y, 0.05, 2000)) == "converged"
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        h = gd_history(X, Y, 0.5, 2000)
    assert len(h) == 2001
    assert diagnose(h) == "diverged"


def test_a_tiny_rate_is_still_falling():
    assert diagnose(gd_history(X, Y, 0.0005, 100)) == "still falling"


def test_diagnose_by_hand():
    assert diagnose([10.0, 5.0, float("nan")]) == "diverged"
    assert diagnose([10.0, 12.0]) == "diverged"
    assert diagnose([10.0, 4.0, 2.0] + [1.0] * 11) == "converged"
    assert diagnose(list(np.linspace(10, 1, 30))) == "still falling"
    assert diagnose([5.0, 5.0]) == "converged"


def test_best_rate():
    assert best_rate(X, Y, [0.5, 0.0005, 0.05, 0.01], 2000) == 0.05
    assert best_rate(X, Y, [0.5, 0.0005], 100) == 0.0005
    with pytest.raises(ValueError):
        best_rate(X, Y, [0.5, 1.0], 200)

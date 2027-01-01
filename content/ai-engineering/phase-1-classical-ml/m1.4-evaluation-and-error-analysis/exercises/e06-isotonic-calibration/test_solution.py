import numpy as np
import pytest
from solution import apply_isotonic, fit_isotonic, pav


def test_pav_by_hand():
    assert pav([1, 3, 2, 4]).tolist() == [1.0, 2.5, 2.5, 4.0]
    assert pav([0, 1, 0, 0, 1, 1]).tolist() == pytest.approx([0, 1 / 3, 1 / 3, 1 / 3, 1, 1])


def test_pav_merges_backwards_more_than_once():
    assert pav([3, 4, 1]).tolist() == pytest.approx([8 / 3] * 3)
    assert pav([5, 1, 1, 1]).tolist() == pytest.approx([2.0] * 4)


def test_pav_keeps_monotone_input_and_the_mean():
    assert pav([0.1, 0.2, 0.2, 0.9]).tolist() == pytest.approx([0.1, 0.2, 0.2, 0.9])
    rng = np.random.default_rng(0)
    v = rng.random(50)
    f = pav(v)
    assert np.all(np.diff(f) >= -1e-12)
    assert f.mean() == pytest.approx(v.mean())


def test_fit_sorts_by_score():
    xs, fitted = fit_isotonic([0.9, 0.1, 0.5, 0.7], [1, 0, 1, 0])
    assert xs.tolist() == [0.1, 0.5, 0.7, 0.9]
    assert fitted.tolist() == pytest.approx([0.0, 0.5, 0.5, 1.0])


def test_apply_is_a_step_function():
    model = (np.array([0.1, 0.5, 0.7, 0.9]), np.array([0.0, 0.5, 0.5, 1.0]))
    out = apply_isotonic(model, [0.05, 0.1, 0.6, 0.89, 0.9, 0.99])
    assert out.tolist() == [0.0, 0.0, 0.5, 0.5, 1.0, 1.0]


def test_calibration_fixes_an_overconfident_model():
    rng = np.random.default_rng(1)
    def rows(n):
        true_p = rng.uniform(0.02, 0.6, n)
        return np.sqrt(true_p), (rng.random(n) < true_p).astype(int)   # scores too high
    s_val, y_val = rows(3000)
    s_test, y_test = rows(3000)
    model = fit_isotonic(s_val, y_val)
    fixed = apply_isotonic(model, s_test)
    def brier(p, y):
        return float(np.mean((p - y) ** 2))
    assert brier(fixed, y_test) < brier(s_test, y_test) - 0.03
    assert abs(fixed.mean() - y_test.mean()) < 0.02

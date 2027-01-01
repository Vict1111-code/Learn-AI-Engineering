import warnings

import numpy as np
import pytest
from solution import apply_scaler, curvature_ratio, fit_scaler, steps_to_fit

rng = np.random.default_rng(2)
km = rng.uniform(1, 40, 200)
parcels = rng.integers(1, 13, 200).astype(float)
RAW = np.column_stack([km * 1000, parcels])               # metres and parcels
COST = 0.05 * km * 1000 + 300 * parcels + 500              # synthetic cost in naira, no noise


def test_scaler_values_and_constant_column():
    X = np.array([[1.0, 5.0, 7.0], [3.0, 5.0, 9.0], [5.0, 5.0, 11.0]])
    mean, std = fit_scaler(X)
    assert mean == pytest.approx([3.0, 5.0, 9.0])
    assert std == pytest.approx([np.sqrt(8 / 3), 1.0, np.sqrt(8 / 3)])
    Z = apply_scaler(X, mean, std)
    assert np.all(np.isfinite(Z))
    assert Z[:, 1] == pytest.approx([0.0, 0.0, 0.0])
    assert Z.mean(axis=0) == pytest.approx([0, 0, 0], abs=1e-12)


def test_apply_uses_the_given_numbers_and_leaves_x_alone():
    X = RAW.copy()
    mean, std = fit_scaler(RAW[:150])
    Z = apply_scaler(X[150:], mean, std)
    assert np.array_equal(X, RAW)
    assert Z == pytest.approx((RAW[150:] - mean) / std)


def test_scaling_makes_the_bowl_round():
    assert curvature_ratio(RAW) > 1e6
    mean, std = fit_scaler(RAW)
    assert curvature_ratio(apply_scaler(RAW, mean, std)) < 1.5


def test_raw_inputs_never_arrive_or_diverge():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert steps_to_fit(RAW, COST, lr=1e-9, max_steps=2000) is None   # too slow along parcels
        assert steps_to_fit(RAW, COST, lr=1e-3, max_steps=2000) is None   # explodes along metres


def test_scaled_inputs_arrive_quickly():
    mean, std = fit_scaler(RAW)
    Z = apply_scaler(RAW, mean, std)
    steps = steps_to_fit(Z, COST, lr=0.3, tol=1e-6)
    assert steps is not None and steps < 200


def test_returns_zero_when_already_fitted():
    X = np.array([[1.0], [2.0], [3.0]])
    assert steps_to_fit(X, np.zeros(3), lr=0.1) == 0

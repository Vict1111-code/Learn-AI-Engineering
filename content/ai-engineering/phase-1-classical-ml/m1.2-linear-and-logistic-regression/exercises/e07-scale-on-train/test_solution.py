import numpy as np
import pytest
from solution import fit_scaler, transform, unscale_weights

rng = np.random.default_rng(0)
INCOME = rng.normal(200_000, 50_000, 300)
LATE = rng.integers(0, 7, 300).astype(float)
X = np.column_stack([INCOME, LATE])
X_TRAIN, X_TEST = X[:200], X[200:]


def test_training_columns_become_mean_0_std_1():
    mean, std = fit_scaler(X_TRAIN)
    Z = transform(X_TRAIN, mean, std)
    assert Z.mean(axis=0) == pytest.approx([0, 0], abs=1e-10)
    assert Z.std(axis=0) == pytest.approx([1, 1])


def test_test_rows_use_the_training_statistics():
    mean, std = fit_scaler(X_TRAIN)
    Z = transform(X_TEST, mean, std)
    assert Z == pytest.approx((X_TEST - X_TRAIN.mean(axis=0)) / X_TRAIN.std(axis=0))
    assert not np.allclose(Z.mean(axis=0), 0, atol=1e-6)    # not re-centred on test rows


def test_constant_column_does_not_divide_by_zero():
    Xc = np.column_stack([X_TRAIN[:, 0], np.full(200, 4.0)])
    mean, std = fit_scaler(Xc)
    assert std[1] == 1.0
    assert np.all(transform(Xc, mean, std)[:, 1] == 0.0)


def test_unscaled_weights_give_the_same_predictions():
    mean, std = fit_scaler(X_TRAIN)
    w = np.array([0.3, 0.9, -1.2])
    w_orig = unscale_weights(w, mean, std)
    assert w_orig.shape == (3,)
    scaled_pred = w[0] + transform(X_TEST, mean, std) @ w[1:]
    assert w_orig[0] + X_TEST @ w_orig[1:] == pytest.approx(scaled_pred)


def test_unscaled_weights_are_in_original_units():
    mean, std = fit_scaler(X_TRAIN)
    w_orig = unscale_weights([1.0, 2.0, 3.0], mean, std)
    assert w_orig[1] == pytest.approx(2.0 / X_TRAIN[:, 0].std())
    assert w_orig[2] == pytest.approx(3.0 / X_TRAIN[:, 1].std())


def test_fit_in_scaled_space_recovers_the_true_slopes():
    y = 50 + 0.0004 * X_TRAIN[:, 0] - 7 * X_TRAIN[:, 1]       # exact, no noise
    mean, std = fit_scaler(X_TRAIN)
    A = np.column_stack([np.ones(200), transform(X_TRAIN, mean, std)])
    w, *_ = np.linalg.lstsq(A, y, rcond=None)
    assert unscale_weights(w, mean, std) == pytest.approx([50, 0.0004, -7], rel=1e-6)

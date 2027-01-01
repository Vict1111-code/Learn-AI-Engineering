import numpy as np
import pytest
from solution import mae, mse, r2, rmse, train_test_report

Y = [1200, 1500, 900, 1100]                       # naira per tuber
P = [1100, 1600, 1000, 1100]


def test_by_hand():
    assert mse(Y, P) == pytest.approx(7500.0)
    assert rmse(Y, P) == pytest.approx(np.sqrt(7500.0))
    assert mae(Y, P) == pytest.approx(75.0)
    # mean 1175; SS_tot = 625 + 105625 + 75625 + 5625 = 187500; SS_res = 30000
    assert r2(Y, P) == pytest.approx(1 - 30000 / 187500)
    assert all(isinstance(f(Y, P), float) for f in (mse, rmse, mae, r2))


def test_perfect_and_mean_predictions():
    assert r2(Y, Y) == 1.0 and mse(Y, Y) == 0.0
    assert r2(Y, [1175] * 4) == pytest.approx(0.0)
    assert r2(Y, [2000] * 4) < 0                   # worse than predicting the mean


def test_constant_target():
    assert r2([5, 5, 5], [5, 5, 5]) == 1.0
    assert r2([5, 5, 5], [5, 6, 5]) == 0.0


def test_an_odd_day_hurts_rmse_more_than_mae():
    y = [1000] * 9 + [5000]
    p = [1000] * 10
    assert mae(y, p) == pytest.approx(400.0)
    assert rmse(y, p) == pytest.approx(np.sqrt(4000 ** 2 / 10))
    assert rmse(y, p) > 3 * mae(y, p)


def test_report_layout_and_gap():
    rep = train_test_report(Y, Y, Y, P)
    assert set(rep) == {"train", "test", "r2_gap"}
    assert set(rep["train"]) == set(rep["test"]) == {"mse", "rmse", "mae", "r2"}
    assert rep["train"]["r2"] == 1.0
    assert rep["r2_gap"] == pytest.approx(1.0 - r2(Y, P))


def test_memorising_model_has_a_big_gap():
    rng = np.random.default_rng(0)
    y_tr, y_te = rng.normal(1200, 200, 50), rng.normal(1200, 200, 50)
    rep = train_test_report(y_tr, y_tr + rng.normal(0, 5, 50), y_te, y_te + rng.normal(0, 190, 50))
    assert rep["train"]["r2"] > 0.99
    assert rep["r2_gap"] > 0.5

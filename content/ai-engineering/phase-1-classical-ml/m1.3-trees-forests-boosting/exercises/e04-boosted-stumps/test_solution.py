import numpy as np
from solution import fit_stump, fit_boosted, predict_boosted

x = np.linspace(0, 10, 100)
y_step = np.where(x <= 5, 1.0, 9.0)


def mse(a, b):
    return float(np.mean((a - b) ** 2))


def test_stump_finds_step():
    t, lv, rv = fit_stump(x, y_step)
    assert 4.9 < t < 5.2 and lv == 1.0 and rv == 9.0


def test_stump_constant_x():
    assert fit_stump([2, 2, 2], [1.0, 2.0, 6.0]) == (None, 3.0, 3.0)


def test_base_is_mean_with_zero_rounds():
    m = fit_boosted(x, y_step, n_rounds=0, lr=0.5)
    assert abs(m["base"] - y_step.mean()) < 1e-12
    assert np.allclose(predict_boosted(m, x), y_step.mean())


def test_one_full_round_fits_a_step_exactly():
    m = fit_boosted(x, y_step, n_rounds=1, lr=1.0)
    assert mse(predict_boosted(m, x), y_step) < 1e-12


def test_training_error_never_increases():
    rng = np.random.default_rng(0)
    y = np.sin(x) + rng.normal(0, 0.2, 100)
    errs = [mse(predict_boosted(fit_boosted(x, y, r, 0.3), x), y) for r in (0, 1, 2, 5, 10, 40)]
    assert all(b <= a + 1e-12 for a, b in zip(errs, errs[1:]))
    assert errs[-1] < errs[0] * 0.5


def test_smaller_learning_rate_is_slower():
    y = np.sin(x)
    fast = mse(predict_boosted(fit_boosted(x, y, 5, 1.0), x), y)
    slow = mse(predict_boosted(fit_boosted(x, y, 5, 0.1), x), y)
    assert slow > fast


def test_predict_shape_and_new_points():
    m = fit_boosted(x, y_step, n_rounds=3, lr=1.0)
    p = predict_boosted(m, np.array([0.0, 5.0, 10.0]))
    assert p.shape == (3,) and p[0] < p[2]

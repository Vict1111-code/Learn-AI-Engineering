import warnings

import numpy as np
import pytest
from solution import badly_scaled, fit_standard, split_in_order, transform


def days(n=50, seed=3):
    rng = np.random.default_rng(seed)
    X = np.column_stack([rng.normal(1, 0.5, n), rng.normal(0, 1, n), 80_000 + 9_000 * rng.normal(size=n),
                         rng.normal(2, 0.3, n), np.full(n, 7.0), rng.normal(0, 2, n)])
    return X, np.arange(n, dtype=float)


def test_the_split_keeps_time_order():
    X, y = days(50)
    Xtr, Xte, ytr, yte = split_in_order(X, y, 0.2)
    assert len(Xtr) == 40 and len(Xte) == 10
    assert ytr.tolist() == list(range(40)) and yte.tolist() == list(range(40, 50))
    assert np.array_equal(Xte, X[40:])


def test_the_split_rounds_down_but_keeps_one_test_row():
    X, y = days(7)
    assert len(split_in_order(X, y, 0.2)[1]) == 1          # int(1.4) = 1
    assert len(split_in_order(X, y, 0.1)[1]) == 1          # int(0.7) = 0, but at least 1


def test_the_split_refuses_nonsense():
    X, y = days(2)
    for share in (0.0, 1.0, 1.5):
        with pytest.raises(ValueError):
            split_in_order(X, y, share)
    with pytest.raises(ValueError):
        split_in_order(X[:1], y[:1], 0.5)


def test_the_scaler_uses_only_the_rows_it_is_given():
    X, y = days()
    Xtr, Xte, _, _ = split_in_order(X, y, 0.2)
    stats = fit_standard(Xtr)
    Z = transform(Xtr, stats)
    assert np.allclose(Z[:, [0, 1, 2, 3, 5]].mean(axis=0), 0) and np.allclose(Z[:, [0, 1, 2, 3, 5]].std(axis=0), 1)
    assert np.allclose(stats[0], Xtr.mean(axis=0))
    assert not np.allclose(stats[0], X.mean(axis=0))


def test_a_constant_column_becomes_zero_not_nan():
    X, _ = days()
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        stats = fit_standard(X)
        Z = transform(X, stats)
    assert stats[1][4] == 1.0 and (Z[:, 4] == 0).all()


def test_one_new_day_uses_the_old_stats():
    X, _ = days()
    stats = fit_standard(X[:40])
    one = transform(X[45:46], stats)
    assert one.shape == (1, 6) and np.allclose(one, (X[45] - stats[0]) / stats[1])


def test_badly_scaled_finds_the_lux_and_the_constant_columns():
    X, _ = days()
    assert badly_scaled(X) == [2, 4]
    assert badly_scaled(transform(X, fit_standard(X))) == [4]          # after scaling only the constant one is left
    assert badly_scaled(X, ratio=1e9) == [4]

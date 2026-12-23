import numpy as np
import pytest
from solution import apply_encoding, fit_encoding, out_of_fold_encoding

CATS = ["a", "a", "a", "a", "b", "b", "c", "d"]
Y = [1, 1, 1, 0, 0, 0, 1, 0]


def test_smoothing_formula():
    mapping, g = fit_encoding(CATS, Y, smoothing=2.0)
    assert g == pytest.approx(0.5)
    assert mapping["a"] == pytest.approx((3 + 2 * 0.5) / 6)
    assert mapping["b"] == pytest.approx((0 + 1) / 4)
    assert mapping["c"] == pytest.approx((1 + 1) / 3)


def test_no_smoothing_is_the_plain_mean_and_heavy_smoothing_is_the_global_mean():
    plain, _ = fit_encoding(CATS, Y, smoothing=0.0)
    heavy, g = fit_encoding(CATS, Y, smoothing=1e9)
    assert plain["a"] == 0.75 and plain["c"] == 1.0
    assert all(v == pytest.approx(g, abs=1e-6) for v in heavy.values())


def test_unseen_category_gets_the_global_mean():
    mapping, g = fit_encoding(CATS, Y)
    assert apply_encoding(["zzz", "a"], mapping, g) == pytest.approx([g, mapping["a"]])


def test_integer_categories_work():
    mapping, g = fit_encoding([7, 7, 9], [1, 0, 1], smoothing=0.0)
    assert apply_encoding([7, 9, 1], mapping, g) == pytest.approx([0.5, 1.0, 2 / 3])


def test_out_of_fold_value_never_depends_on_the_rows_own_fold():
    folds = np.array([0, 1, 0, 1, 0, 1, 0, 1])
    base = out_of_fold_encoding(CATS, Y, folds)
    flipped = np.array(Y)
    flipped[folds == 0] = 1 - flipped[folds == 0]
    again = out_of_fold_encoding(CATS, flipped, folds)
    assert again[folds == 0] == pytest.approx(base[folds == 0])
    assert not np.allclose(again[folds == 1], base[folds == 1])


def test_random_ids_carry_no_signal_out_of_fold_but_look_brilliant_when_leaked():
    r = np.random.default_rng(0)
    ids, y = r.integers(0, 1500, 3000), r.integers(0, 2, 3000)
    folds = r.integers(0, 5, 3000)
    leaked = apply_encoding(ids, *fit_encoding(ids, y, smoothing=1.0))
    honest = out_of_fold_encoding(ids, y, folds, smoothing=1.0)
    assert np.corrcoef(leaked, y)[0, 1] > 0.5
    assert abs(np.corrcoef(honest, y)[0, 1]) < 0.1

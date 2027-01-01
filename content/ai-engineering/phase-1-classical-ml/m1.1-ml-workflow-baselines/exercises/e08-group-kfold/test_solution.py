import numpy as np
import pytest
from solution import folds_are_clean, group_kfold

GROUPS = np.repeat(np.arange(20), 6)            # 20 customers, 6 months each


def test_k_folds_of_sorted_arrays():
    folds = group_kfold(GROUPS, 5, seed=0)
    assert len(folds) == 5
    for train, val in folds:
        assert np.all(np.diff(train) > 0) and np.all(np.diff(val) > 0)
        assert len(train) + len(val) == len(GROUPS)


def test_no_customer_on_both_sides_and_full_cover():
    folds = group_kfold(GROUPS, 5, seed=1)
    for train, val in folds:
        assert not set(GROUPS[train].tolist()) & set(GROUPS[val].tolist())
    all_val = np.sort(np.concatenate([v for _, v in folds]))
    assert all_val.tolist() == list(range(len(GROUPS)))
    assert folds_are_clean(folds, GROUPS)


def test_each_fold_holds_whole_customers():
    for _, val in group_kfold(GROUPS, 4, seed=2):
        assert len(val) == 30                   # 5 customers x 6 rows


def test_same_seed_same_folds_different_seed_differs():
    a = group_kfold(GROUPS, 5, seed=3)
    b = group_kfold(GROUPS, 5, seed=3)
    c = group_kfold(GROUPS, 5, seed=4)
    assert all(np.array_equal(x[1], y[1]) for x, y in zip(a, b))
    assert any(not np.array_equal(x[1], y[1]) for x, y in zip(a, c))


def test_string_ids_and_bad_k():
    g = np.array(["ada", "bola", "ada", "chi", "bola", "chi", "dayo"])
    folds = group_kfold(g, 2, seed=0)
    assert folds_are_clean(folds, g)
    with pytest.raises(ValueError):
        group_kfold(g, 1, seed=0)
    with pytest.raises(ValueError):
        group_kfold(g, 5, seed=0)


def test_checker_catches_a_row_split():
    rng = np.random.default_rng(0)
    rows = rng.permutation(len(GROUPS))
    leaky = [(np.sort(rows[:96]), np.sort(rows[96:]))]
    assert folds_are_clean(leaky, GROUPS) is False


def test_checker_catches_missing_rows():
    folds = group_kfold(GROUPS, 5, seed=0)
    assert folds_are_clean(folds[:4], GROUPS) is False

import numpy as np
import pytest
from solution import choose_l2, cross_val_accuracy, fit_reward_model, kfold_indices, make_preferences


def test_five_folds_of_ten():
    folds = kfold_indices(10, 5)
    assert [test for _, test in folds] == [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9]]
    assert folds[1][0] == [0, 1, 4, 5, 6, 7, 8, 9]
    assert all(type(i) is int for train, test in folds for i in train + test)


def test_uneven_folds():
    folds = kfold_indices(11, 3)
    assert [len(test) for _, test in folds] == [4, 4, 3]
    assert [folds[2][1][0], folds[2][1][-1]] == [8, 10]


def test_each_item_is_tested_once_and_never_trained_on():
    folds = kfold_indices(23, 4)
    tested = sorted(i for _, test in folds for i in test)
    assert tested == list(range(23))
    assert all(not set(train) & set(test) and len(train) + len(test) == 23 for train, test in folds)


def test_bad_k():
    for n, k in [(5, 1), (5, 6), (0, 2)]:
        with pytest.raises(ValueError):
            kfold_indices(n, k)


def test_cross_validation_by_hand():
    good, bad = make_preferences(50, seed=3)
    got = cross_val_accuracy(good, bad, 0.1, k=5)
    want = []
    for i in range(5):
        test = list(range(10 * i, 10 * i + 10))
        train = [j for j in range(50) if j not in test]
        w = fit_reward_model(good[train], bad[train], 0.1)
        want.append(float(((good[test] - bad[test]) @ w > 0).mean()))
    assert got == pytest.approx(want)


def test_choose_the_best_mean():
    good, bad = make_preferences(200, seed=0)
    grid = [0.0, 0.03, 0.3, 3.0]
    best, means = choose_l2(good, bad, grid)
    assert sorted(means) == grid
    assert means[best] == pytest.approx(max(means.values()))
    assert all(best >= l2 for l2, m in means.items() if max(means.values()) - m < 1e-9)
    folds = cross_val_accuracy(good, bad, 0.0)
    assert max(folds) - min(folds) > max(means.values()) - min(means.values()), "the folds disagree more than the settings"


def test_on_a_tie_the_largest_wins():
    rng = np.random.default_rng(1)
    bad = rng.normal(size=(30, 3))
    good = bad.copy()
    good[:, 0] += 1.0                      # only feature 0 matters, and it always decides
    best, means = choose_l2(good, bad, [0.0, 0.1, 1.0], k=3)
    assert set(means.values()) == {1.0} and best == 1.0

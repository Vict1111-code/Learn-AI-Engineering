import pytest
from solution import group_kfold, kfold_indices, leaks

FAMILIES = ["order", "order", "refund", "order", "refund", "login", "order", "login", "card", "card"]


def test_kfold_sizes_and_positions():
    folds = kfold_indices(7, 3)
    assert [test for _, test in folds] == [[0, 1, 2], [3, 4], [5, 6]]
    assert folds[1][0] == [0, 1, 2, 5, 6]
    for train, test in folds:
        assert sorted(train + test) == list(range(7))


def test_kfold_errors():
    with pytest.raises(ValueError):
        kfold_indices(5, 1)
    with pytest.raises(ValueError):
        kfold_indices(3, 4)


def test_plain_kfold_leaks_families():
    found = leaks(kfold_indices(len(FAMILIES), 5), FAMILIES)
    assert found[0] == ["order"]
    assert any(found)


def test_group_kfold_assigns_big_families_first():
    folds = group_kfold(FAMILIES, 3)
    assert [test for _, test in folds] == [[0, 1, 3, 6], [2, 4, 8, 9], [5, 7]]
    for train, test in folds:
        assert sorted(train + test) == list(range(len(FAMILIES)))


def test_group_kfold_never_leaks():
    for k in (2, 3, 4):
        assert all(x == [] for x in leaks(group_kfold(FAMILIES, k), FAMILIES))


def test_group_kfold_errors():
    with pytest.raises(ValueError):
        group_kfold(FAMILIES, 5)
    with pytest.raises(ValueError):
        group_kfold(FAMILIES, 1)

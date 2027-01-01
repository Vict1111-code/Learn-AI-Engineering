import numpy as np
import pytest
from solution import Loader, steps_per_epoch, total_steps

X = np.arange(20).reshape(10, 2) * 1.0
Y = np.arange(10)


def epoch_rows(loader):
    return [yb.tolist() for _, yb in loader]


def test_counting():
    assert steps_per_epoch(10, 4) == 3
    assert steps_per_epoch(10, 4, drop_last=True) == 2
    assert steps_per_epoch(12, 4) == 3 and steps_per_epoch(12, 4, drop_last=True) == 3
    assert total_steps(50_000, 128, 10) == 391 * 10
    assert total_steps(50_000, 128, 10, drop_last=True) == 390 * 10


def test_no_shuffle_keeps_the_order_and_pairs():
    loader = Loader(X, Y, 4)
    batches = list(loader)
    assert len(loader) == 3 and len(batches) == 3
    assert [yb.tolist() for _, yb in batches] == [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9]]
    for xb, yb in batches:
        assert np.array_equal(xb[:, 0], 2.0 * yb)          # rows stay with their labels


def test_shuffle_every_row_once_and_a_new_order_each_epoch():
    loader = Loader(X, Y, 3, shuffle=True, seed=1)
    first, second = epoch_rows(loader), epoch_rows(loader)
    assert sorted(sum(first, [])) == list(range(10))
    assert sorted(sum(second, [])) == list(range(10))
    assert first != second
    assert [len(b) for b in first] == [3, 3, 3, 1]


def test_same_seed_same_run():
    a = Loader(X, Y, 4, shuffle=True, seed=7)
    b = Loader(X, Y, 4, shuffle=True, seed=7)
    assert [epoch_rows(a) for _ in range(3)] == [epoch_rows(b) for _ in range(3)]
    c = Loader(X, Y, 4, shuffle=True, seed=8)
    assert epoch_rows(Loader(X, Y, 4, shuffle=True, seed=7)) != epoch_rows(c)


def test_drop_last():
    loader = Loader(X, Y, 4, shuffle=True, seed=0, drop_last=True)
    rows = epoch_rows(loader)
    assert len(loader) == 2 and [len(b) for b in rows] == [4, 4]
    assert len(set(sum(rows, []))) == 8


def test_bad_input_and_no_mutation():
    with pytest.raises(ValueError):
        Loader(X, Y[:9], 4)
    with pytest.raises(ValueError):
        Loader(X, Y, 0)
    before = X.copy()
    list(Loader(X, Y, 4, shuffle=True))
    assert np.array_equal(X, before)

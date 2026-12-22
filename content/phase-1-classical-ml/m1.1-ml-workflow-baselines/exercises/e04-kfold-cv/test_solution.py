import numpy as np
import pytest
from solution import kfold_indices, cross_validate


def test_every_row_validated_exactly_once():
    folds = kfold_indices(23, 5, seed=0)
    assert len(folds) == 5
    all_val = np.concatenate([v for _, v in folds])
    assert sorted(all_val.tolist()) == list(range(23))


def test_sizes_balanced_and_disjoint():
    folds = kfold_indices(23, 5, seed=1)
    sizes = [len(v) for _, v in folds]
    assert max(sizes) - min(sizes) <= 1
    for tr, va in folds:
        assert not set(tr) & set(va)
        assert len(tr) + len(va) == 23


def test_reproducible_and_sorted():
    a = kfold_indices(40, 4, seed=9)
    b = kfold_indices(40, 4, seed=9)
    assert all(np.array_equal(x[1], y[1]) for x, y in zip(a, b))
    assert all(np.all(np.diff(v) > 0) for _, v in a)


def test_bad_k():
    with pytest.raises(ValueError):
        kfold_indices(10, 1, 0)
    with pytest.raises(ValueError):
        kfold_indices(3, 4, 0)


def test_cross_validate_calls_and_stats():
    calls = []

    def ev(tr, va):
        calls.append((len(tr), len(va)))
        return len(va) / 10

    r = cross_validate(ev, n=20, k=4, seed=0)
    assert len(calls) == 4 and all(c == (15, 5) for c in calls)
    assert r["scores"] == [0.5] * 4 and r["mean"] == 0.5 and r["std"] == 0.0


def test_std_is_population_std():
    vals = iter([0.8, 0.9, 1.0])
    r = cross_validate(lambda tr, va: next(vals), n=9, k=3, seed=0)
    assert abs(r["std"] - np.std([0.8, 0.9, 1.0])) < 1e-12

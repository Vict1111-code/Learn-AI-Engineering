import numpy as np
from solution import split_indices


def test_sizes_and_cover():
    tr, te = split_indices(100, 0.2, seed=0)
    assert len(te) == 20 and len(tr) == 80
    assert set(tr) | set(te) == set(range(100))
    assert not set(tr) & set(te)


def test_sorted_integer_arrays():
    tr, te = split_indices(50, 0.3, seed=1)
    assert np.all(np.diff(tr) > 0) and np.all(np.diff(te) > 0)
    assert tr.dtype.kind == "i" and te.dtype.kind == "i"


def test_reproducible_and_seed_sensitive():
    a = split_indices(200, 0.25, seed=7)
    b = split_indices(200, 0.25, seed=7)
    c = split_indices(200, 0.25, seed=8)
    assert np.array_equal(a[1], b[1])
    assert not np.array_equal(a[1], c[1])


def test_global_random_state_untouched():
    np.random.seed(123)
    before = np.random.rand()
    np.random.seed(123)
    split_indices(100, 0.2, seed=5)
    assert np.random.rand() == before


def test_stratified_keeps_class_share():
    y = np.array([1] * 12 + [0] * 88)
    tr, te = split_indices(100, 0.25, seed=3, stratify=y)
    assert y[te].sum() == 3          # 12 * 0.25
    assert (y[te] == 0).sum() == 22  # 88 * 0.25
    assert set(tr) | set(te) == set(range(100))


def test_stratified_wrong_length_raises():
    import pytest
    with pytest.raises(ValueError):
        split_indices(10, 0.2, seed=0, stratify=np.zeros(9))

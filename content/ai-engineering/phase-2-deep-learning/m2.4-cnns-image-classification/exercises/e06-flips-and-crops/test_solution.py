import numpy as np
import pytest
from solution import augment, hflip, pad_and_crop, random_offsets

X = np.arange(2 * 4 * 5, dtype=float).reshape(2, 4, 5)


def test_hflip_mirrors_left_right():
    F = hflip(X)
    assert F.shape == X.shape
    assert F[0, 0].tolist() == [4.0, 3.0, 2.0, 1.0, 0.0]
    assert np.array_equal(hflip(F), X)


def test_centre_offset_is_identity_and_shifts_move_pixels():
    assert np.array_equal(pad_and_crop(X, 2, [(2, 2), (2, 2)]), X)
    S = pad_and_crop(X, 2, [(2, 3), (0, 2)])
    assert S[0, :, :4].tolist() == X[0, :, 1:].tolist()        # moved one pixel left
    assert S[0, :, 4].tolist() == [0.0, 0.0, 0.0, 0.0]          # zeros came in on the right
    assert S[1, 2:].tolist() == X[1, :2].tolist()               # moved two rows down
    assert S[1, :2].tolist() == [[0.0] * 5, [0.0] * 5]


def test_bad_offsets():
    with pytest.raises(ValueError):
        pad_and_crop(X, 2, [(2, 2)])
    with pytest.raises(ValueError):
        pad_and_crop(X, 2, [(2, 2), (5, 0)])


def test_random_offsets_are_ints_in_range_and_seeded():
    a = random_offsets(50, 3, seed=1)
    assert len(a) == 50 and all(isinstance(v, int) for pair in a for v in pair)
    assert all(0 <= v <= 6 for pair in a for v in pair)
    assert a == random_offsets(50, 3, seed=1) and a != random_offsets(50, 3, seed=2)


def test_augment_is_repeatable_and_keeps_the_input():
    before = X.copy()
    a, fa = augment(X, 1, seed=3)
    b, fb = augment(X, 1, seed=3)
    assert np.array_equal(a, b) and np.array_equal(fa, fb)
    assert np.array_equal(X, before)
    assert a.shape == X.shape


def test_augment_follows_its_own_draws():
    rng = np.random.default_rng(5)
    flips = rng.random(2) < 0.5
    offsets = [tuple(map(int, p)) for p in rng.integers(0, 3, size=(2, 2)).tolist()]
    expected = pad_and_crop(np.where(flips[:, None, None], X[:, :, ::-1], X), 1, offsets)
    got, f = augment(X, 1, seed=5)
    assert np.array_equal(f, flips) and np.array_equal(got, expected)
    plain, f0 = augment(X, 1, seed=5, flip=False)
    assert not f0.any() and np.array_equal(plain, pad_and_crop(X, 1, offsets))

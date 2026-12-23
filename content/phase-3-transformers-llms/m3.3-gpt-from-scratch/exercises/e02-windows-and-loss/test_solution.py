import numpy as np
import pytest
from solution import all_windows, bits_per_character, cross_entropy, perplexity, random_batch


def test_random_batch():
    data = np.arange(100, 200)
    x, y = random_batch(data, 8, 32, np.random.default_rng(0))
    assert x.shape == y.shape == (32, 8)
    assert (y == x + 1).all() and (np.diff(x, axis=1) == 1).all()
    assert len(set(x[:, 0].tolist())) > 10


def test_random_batch_reaches_both_ends():
    data = np.arange(12)
    x, y = random_batch(data, 8, 500, np.random.default_rng(1))
    assert set(x[:, 0].tolist()) == {0, 1, 2, 3} and y.max() == 11


def test_random_batch_is_repeatable():
    data = np.arange(1000)
    a, b = (random_batch(data, 5, 9, np.random.default_rng(3))[0] for _ in range(2))
    assert np.array_equal(a, b)


def test_all_windows():
    x, y = all_windows(np.arange(11), 3)
    assert x.tolist() == [[0, 1, 2], [3, 4, 5], [6, 7, 8]] and y.tolist() == [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    x, y = all_windows(np.arange(10), 3)
    assert x.shape == (3, 3) and y[-1, -1] == 9
    assert all_windows(np.arange(9), 3)[0].shape == (2, 3)


def test_too_short():
    all_windows(np.arange(4), 3)
    random_batch(np.arange(4), 3, 2, np.random.default_rng(0))
    for call in (lambda: all_windows(np.arange(3), 3), lambda: random_batch(np.arange(3), 3, 2, np.random.default_rng(0))):
        with pytest.raises(ValueError):
            call()


def test_cross_entropy():
    assert cross_entropy(np.zeros((2, 5, 7)), np.zeros((2, 5), int)) == pytest.approx(np.log(7))
    logits = np.log(np.array([[0.5, 0.25, 0.25], [0.1, 0.1, 0.8]]))
    assert cross_entropy(logits, np.array([0, 2])) == pytest.approx(-(np.log(0.5) + np.log(0.8)) / 2)


def test_cross_entropy_with_large_scores():
    with np.errstate(all="raise", under="ignore"):
        assert cross_entropy(np.array([[1000.0, 0.0]]), np.array([0])) == pytest.approx(0)
        assert cross_entropy(np.array([[1000.0, 0.0]]), np.array([1])) == pytest.approx(1000)


def test_the_two_colleagues():
    letters = bits_per_character(1.6, tokens=1000, characters=1000)
    tokens = bits_per_character(4.4, tokens=1000, characters=3500)
    assert letters == pytest.approx(2.3083, abs=1e-3) and tokens == pytest.approx(1.8137, abs=1e-3)


def test_perplexity():
    assert perplexity(np.log(50)) == pytest.approx(50) and perplexity(0) == 1

import numpy as np
import pytest
from solution import rotary, rotary_scores, sinusoidal

rng = np.random.default_rng(0)


def test_sinusoidal_values():
    p = sinusoidal(50, 8)
    assert p.shape == (50, 8)
    assert np.allclose(p[0], [0, 1] * 4)
    assert np.allclose(p[3, :4], [np.sin(3), np.cos(3), np.sin(0.3), np.cos(0.3)])
    assert np.allclose(p[7, 6:], [np.sin(0.007), np.cos(0.007)])


def test_every_position_is_different():
    p = sinusoidal(1000, 32)
    assert len(np.unique(p.round(9), axis=0)) == 1000


def test_rotary_a_quarter_turn():
    x = np.array([[1.0, 0.0], [0.0, 1.0]])
    got = rotary(x, [np.pi / 2, np.pi / 2])
    assert np.allclose(got, [[0, 1], [-1, 0]])


def test_rotary_pairs_turn_at_different_speeds():
    x = np.array([[1.0, 0.0, 1.0, 0.0]])
    assert np.allclose(rotary(x, [2.0]), [[np.cos(2), np.sin(2), np.cos(0.02), np.sin(0.02)]])
    assert np.allclose(rotary(x, [2.0], base=100), [[np.cos(2), np.sin(2), np.cos(0.2), np.sin(0.2)]])


def test_rotary_keeps_the_length_and_position_zero():
    x = rng.normal(size=(2, 3, 6, 16))
    before = x.copy()
    y = rotary(x, np.arange(6))
    assert y.shape == x.shape and np.array_equal(x, before)
    assert np.allclose(np.linalg.norm(y, axis=-1), np.linalg.norm(x, axis=-1))
    assert np.allclose(y[..., 0, :], x[..., 0, :]) and not np.allclose(y[..., 5, :], x[..., 5, :])


def test_rotary_works_on_whole_numbers():
    assert np.allclose(rotary(np.array([[1, 0]]), [1.0]), [[np.cos(1), np.sin(1)]])


def test_only_the_distance_counts():
    q, k = rng.normal(size=(2, 7, 16)), rng.normal(size=(2, 7, 16))
    a = rotary_scores(q, k)
    assert a.shape == (2, 7, 7) and np.allclose(a, rotary_scores(q, k, start=100))
    same = np.ones((7, 16))
    s = rotary_scores(same, same)
    assert np.allclose(np.diag(s, 2), s[2, 4]) and not np.allclose(s[0, 1], s[0, 3])


def test_the_order_matters_now():
    q, k = rng.normal(size=(4, 8)), rng.normal(size=(4, 8))
    order = [2, 0, 3, 1]
    assert not np.allclose(rotary_scores(q[order], k[order]), rotary_scores(q, k)[order][:, order])


def test_odd_dimension():
    for call in (lambda: sinusoidal(4, 5), lambda: rotary(np.ones((2, 5)), [0, 1]), lambda: rotary_scores(np.ones((2, 5)), np.ones((2, 5)))):
        with pytest.raises(ValueError):
            call()

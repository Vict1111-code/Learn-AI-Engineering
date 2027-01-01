import numpy as np
import pytest
from solution import broadcast_shape, is_silent_broadcast, matmul_shape, reshape_shape

PAIRS = [((8, 1, 5), (7, 1)), ((32, 1), (32,)), ((3,), ()), ((2, 1, 4), (3, 1)), ((0, 3), (1, 3)), ((5, 4), (4,))]


def test_broadcast_matches_numpy():
    for a, b in PAIRS:
        assert broadcast_shape(a, b) == np.broadcast_shapes(a, b), (a, b)
        assert broadcast_shape(b, a) == np.broadcast_shapes(b, a)


def test_broadcast_refuses_misfits():
    for a, b in (((3,), (4,)), ((2, 3), (3, 2)), ((8, 4, 3), (2, 1))):
        with pytest.raises(ValueError):
            broadcast_shape(a, b)


def test_reshape():
    assert reshape_shape((2, 3, 4), (6, -1)) == (6, 4)
    assert reshape_shape((2, 3, 4), (-1,)) == (24,)
    assert reshape_shape((2, 3, 4), (4, 3, 2)) == (4, 3, 2)
    assert reshape_shape((2, 3, 4), (2, -1, 2)) == np.zeros((2, 3, 4)).reshape(2, -1, 2).shape
    for new in ((5, -1), (-1, -1), (7, 4)):
        with pytest.raises(ValueError):
            reshape_shape((2, 3, 4), new)


def test_matmul_matches_numpy():
    for a, b in (((3, 4), (4, 5)), ((10, 3, 4), (4, 2)), ((2, 1, 3, 4), (5, 4, 6))):
        assert matmul_shape(a, b) == np.matmul(np.zeros(a), np.zeros(b)).shape
    with pytest.raises(ValueError):
        matmul_shape((3, 4), (5, 6))
    with pytest.raises(ValueError):
        matmul_shape((2, 3, 4), (3, 4, 5))            # batch sizes 2 and 3 do not fit


def test_the_silent_trap():
    assert is_silent_broadcast((32, 1), (32,))
    assert is_silent_broadcast((1, 5), (5, 1))
    assert not is_silent_broadcast((32,), (32,))
    assert not is_silent_broadcast((1, 1), (1,))       # same number of elements, result (1, 1)
    assert not is_silent_broadcast((4, 8), (8,))        # a real bias: different counts
    assert not is_silent_broadcast((6,), (2, 3))        # does not broadcast at all

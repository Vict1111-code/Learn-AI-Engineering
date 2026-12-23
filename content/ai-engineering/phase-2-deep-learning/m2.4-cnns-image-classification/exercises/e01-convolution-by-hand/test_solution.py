import numpy as np
import pytest
from solution import conv2d, max_pool2d, output_size, receptive_field

rng = np.random.default_rng(0)
X = rng.integers(-3, 4, (2, 5, 6)).astype(float)
W = rng.integers(-2, 3, (3, 2, 3, 3)).astype(float)
B = np.array([1.0, -1.0, 2.0])
# The same input in PyTorch 2.16: conv2d(X, W, B), and with stride=2 and padding=1.
PLAIN = [[[13,4,-3,-8],[-19,-4,11,13],[22,2,16,18]],[[0,-3,12,-9],[3,-1,-5,7],[4,1,0,-4]],[[2,-9,3,25],[16,17,3,0],[-2,-17,-8,3]]]
STRIDE_PAD = [[[-4,5,8],[6,-4,13],[0,10,4]],[[-2,-9,-7],[-8,-1,7],[-2,2,-7]],[[-5,12,1],[22,17,0],[2,5,-15]]]


def test_output_size():
    assert output_size(28, 3) == 26 and output_size(28, 3, padding=1) == 28
    assert output_size(28, 3, stride=2, padding=1) == 14 and output_size(224, 7, 2, 3) == 112
    with pytest.raises(ValueError):
        output_size(2, 3)


def test_same_as_pytorch():
    assert conv2d(X, W, B) == pytest.approx(np.array(PLAIN))


def test_same_as_pytorch_with_stride_and_padding():
    assert conv2d(X, W, B, stride=2, padding=1) == pytest.approx(np.array(STRIDE_PAD))


def test_an_edge_filter_finds_the_edge():
    image = np.zeros((1, 4, 6))
    image[:, :, 3:] = 1
    out = conv2d(image, np.array([[[[-1.0, 1.0]]]]), np.zeros(1))
    assert out[0].tolist() == [[0, 0, 1, 0, 0]] * 4


def test_a_moved_pattern_gives_a_moved_answer():
    a = np.zeros((1, 9, 9))
    a[0, 2:4, 2:5] = [[1, 2, 3], [4, 5, 6]]
    w = rng.normal(size=(1, 1, 3, 3))
    moved = np.roll(a, (2, 3), axis=(1, 2))
    assert conv2d(moved, w, np.zeros(1))[0, 2:, 3:] == pytest.approx(conv2d(a, w, np.zeros(1))[0, :-2, :-3])


def test_input_is_not_changed():
    before = X.copy()
    conv2d(X, W, B, padding=1)
    max_pool2d(X, 2)
    assert np.array_equal(X, before)


def test_max_pool():
    x = np.arange(20.0).reshape(1, 4, 5)
    assert max_pool2d(x, 2).tolist() == [[[6, 8], [16, 18]]]          # the last column is dropped
    assert max_pool2d(-x, 2).tolist() == [[[0, -2], [-10, -12]]]
    assert max_pool2d(X, 2).shape == (2, 2, 3)


def test_receptive_field():
    assert receptive_field([]) == 1
    assert receptive_field([(3, 1)] * 3) == 7
    assert receptive_field([(3, 1), (2, 2), (3, 1), (2, 2), (3, 1)]) == 18
    assert receptive_field([(7, 2), (3, 2), (3, 1)]) == 19

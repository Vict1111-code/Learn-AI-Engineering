import math

import numpy as np
import pytest
from solution import dense, feed_forward, ff_parameters, gelu, neuron, one_token_at_a_time

rng = np.random.default_rng(7)
D, H = 6, 24
W1, B1 = rng.standard_normal((D, H)) * 0.3, rng.standard_normal(H) * 0.1
W2, B2 = rng.standard_normal((H, D)) * 0.3, rng.standard_normal(D) * 0.1


def test_one_neuron_for_the_school():
    marks = np.array([[14.0, 12.0], [6.0, 8.0], [18.0, 17.0]])   # maths, science (invented pupils)
    w, b = np.array([0.2, 0.1]), -3.0
    out = neuron(marks, w, b)
    assert out.shape == (3,)
    assert out.round(3).tolist() == [0.731, 0.269, 0.909]
    assert neuron(marks[0], w, b, "identity") == pytest.approx(0.0 + 0.2 * 14 + 0.1 * 12 - 3.0)
    assert neuron(marks[1], w, b, "relu") == 0.0
    with pytest.raises(ValueError):
        neuron(marks, w, b, "tanh")


def test_gelu():
    assert gelu(0.0) == 0.0
    assert gelu(np.array([1.0, -1.0, 3.0])).round(4).tolist() == [0.8412, -0.1588, 2.9964]
    assert abs(gelu(-10.0)) < 1e-6


def test_dense_shapes():
    x = rng.standard_normal((2, 5, D))
    assert dense(x, W1, B1).shape == (2, 5, H)
    assert np.allclose(dense(np.zeros(D), W1, B1), B1)


def test_feed_forward_keeps_the_shape_and_tokens_stay_apart():
    x = rng.standard_normal((2, 5, D))
    y = feed_forward(x, W1, B1, W2, B2)
    assert y.shape == x.shape
    assert np.allclose(y, one_token_at_a_time(x, W1, B1, W2, B2))
    x2 = x.copy()
    x2[0, 4] += 10.0                                            # change the last token only
    y2 = feed_forward(x2, W1, B1, W2, B2)
    assert np.allclose(y2[0, :4], y[0, :4]) and np.allclose(y2[1], y[1])


def test_without_the_bend_it_is_one_matrix():
    x = rng.standard_normal((4, D))
    two = dense(dense(x, W1, B1), W2, B2)
    one = dense(x, W1 @ W2, B1 @ W2 + B2)
    assert np.allclose(two, one)
    assert not np.allclose(feed_forward(x, W1, B1, W2, B2), one)


def test_parameters():
    assert ff_parameters(768) == 4_722_432
    assert ff_parameters(6, 24) == 6 * 24 + 24 + 24 * 6 + 6
    assert ff_parameters(64, 176) == 22_768

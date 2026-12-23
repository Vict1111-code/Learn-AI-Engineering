import warnings

import numpy as np
import pytest
from solution import attention, causal_mask, padding_mask, softmax

# FREE and CAUSAL were calculated with torch.nn.functional.scaled_dot_product_attention.
Q = np.array([[1.5, -0.3, -2.2, 0.6], [-1.1, -1.4, 0.4, 0.8], [-0.7, -0.4, -0.6, 0.2]])
K = np.array([[-0.9, 1.1, -1.1, 0.1], [-0.6, 0.4, -0.9, -1.5], [0.4, 1.5, 0.9, 0.8]])
V = np.array([[0.2, 1.3], [-1.3, -0.8], [-0.0, -0.7]])
FREE = np.array([[-0.343476, 0.250244], [-0.316324, 0.072906], [-0.404643, 0.180991]])
CAUSAL = np.array([[0.2, 1.3], [-0.44752, 0.393472], [-0.404643, 0.180991]])
rng = np.random.default_rng(0)


def test_softmax():
    x = np.array([[1.0, 2.0, 3.0], [1.0, 1.0, 1.0]])
    assert np.allclose(softmax(x).sum(axis=-1), 1) and np.allclose(softmax(x)[1], 1 / 3)
    assert np.allclose(softmax(x)[0], np.exp([1, 2, 3]) / np.exp([1, 2, 3]).sum())


def test_softmax_with_extreme_numbers():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        got = softmax(np.array([1000.0, 1000.0, -np.inf]))
    assert np.allclose(got, [0.5, 0.5, 0]) and got[2] == 0


def test_masks():
    assert causal_mask(3).tolist() == [[True, False, False], [True, True, False], [True, True, True]]
    m = padding_mask([1, 3], 3)
    assert m.shape == (2, 1, 3) and m.dtype == bool
    assert m[:, 0].tolist() == [[True, False, False], [True, True, True]]


def test_same_numbers_as_pytorch():
    out, w = attention(Q, K, V)
    assert w.shape == (3, 3) and np.allclose(out, FREE, atol=1e-5)


def test_same_numbers_as_pytorch_with_a_causal_mask():
    out, w = attention(Q, K, V, causal_mask(3))
    assert np.allclose(out, CAUSAL, atol=1e-5)
    assert (w[~causal_mask(3)] == 0).all() and np.allclose(w.sum(axis=-1), 1)


def test_batches_heads_and_different_lengths():
    q, k, v = rng.normal(size=(2, 4, 5, 8)), rng.normal(size=(2, 4, 7, 8)), rng.normal(size=(2, 4, 7, 3))
    out, w = attention(q, k, v)
    assert out.shape == (2, 4, 5, 3) and w.shape == (2, 4, 5, 7)
    single, _ = attention(q[1, 2], k[1, 2], v[1, 2])
    assert np.allclose(out[1, 2], single)


def test_equal_keys_give_the_average():
    v = rng.normal(size=(6, 2))
    out, _ = attention(rng.normal(size=(1, 4)), np.ones((6, 4)), v)
    assert np.allclose(out[0], v.mean(axis=0))


def test_padding_has_no_influence():
    x = rng.normal(size=(2, 5, 4))
    mask = causal_mask(5) & padding_mask([3, 5], 5)
    a, w = attention(x, x, x, mask)
    y = x.copy()
    y[0, 3:] = 99.0
    b, _ = attention(y, y, y, mask)
    assert np.allclose(a[0, :3], b[0, :3]) and (w[0, :, 3:] == 0).all()


def test_errors():
    with pytest.raises(ValueError):
        attention(np.ones((2, 3)), np.ones((2, 4)), np.ones((2, 4)))
    with pytest.raises(ValueError):
        attention(np.ones((2, 3)), np.ones((2, 3)), np.ones((2, 3)), np.array([[True, False], [False, False]]))

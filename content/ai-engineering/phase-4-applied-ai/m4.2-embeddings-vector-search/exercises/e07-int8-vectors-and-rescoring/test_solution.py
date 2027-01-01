import numpy as np
import pytest
from solution import dequantize, memory_bytes, quantize, recall, search_with_rescore, top_k


def data(n=300, d=24, seed=0):
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(n, d))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    q = rng.normal(size=(20, d))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    return v, q


def test_quantize_small_example():
    v = np.array([[0.0, 5.0, 1.0], [1.0, 5.0, 3.0], [0.5, 5.0, 2.0]])
    codes, low, scale = quantize(v)
    assert codes.dtype == np.uint8
    assert low.tolist() == [0.0, 5.0, 1.0]
    assert scale.tolist() == pytest.approx([1 / 255, 1.0, 2 / 255])
    assert codes[:, 0].tolist() == [0, 255, 128] and codes[:, 1].tolist() == [0, 0, 0]
    assert np.allclose(dequantize(codes, low, scale)[:, 1], 5.0)


def test_error_is_at_most_half_a_step():
    v, _ = data()
    codes, low, scale = quantize(v)
    err = np.abs(dequantize(codes, low, scale) - v)
    assert np.all(err <= scale / 2 + 1e-12)


def test_top_k_order_and_ties():
    m = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 0.0], [0.5, 0.5]])
    assert top_k(np.array([1.0, 0.0]), m, 3) == [0, 2, 3]
    assert all(type(i) is int for i in top_k(np.array([1.0, 0.0]), m, 2))


def test_rescoring_wins_the_recall_back():
    v, queries = data()
    codes, low, scale = quantize(v)
    approx = dequantize(codes, low, scale)
    plain, rescored = [], []
    for q in queries:
        exact = top_k(q, v, 10)
        plain.append(recall(top_k(q, approx, 10), exact))
        rescored.append(recall(search_with_rescore(q, codes, low, scale, v, 10, 40), exact))
    assert np.mean(plain) < 1.0
    assert np.mean(rescored) == 1.0
    assert min(rescored) >= min(plain)


def test_rescore_with_candidates_equal_to_k_keeps_the_same_set():
    v, queries = data(seed=3)
    codes, low, scale = quantize(v)
    q = queries[0]
    a = set(search_with_rescore(q, codes, low, scale, v, 5, 5))
    assert a == set(top_k(q, dequantize(codes, low, scale), 5))


def test_recall_and_memory():
    assert recall([1, 2, 3], [3, 4]) == 0.5
    m = memory_bytes(2_000_000, 1024)
    assert m == {"float32": 8_192_000_000, "int8": 2_048_008_192}
    assert m["float32"] / m["int8"] == pytest.approx(4.0, abs=1e-3)

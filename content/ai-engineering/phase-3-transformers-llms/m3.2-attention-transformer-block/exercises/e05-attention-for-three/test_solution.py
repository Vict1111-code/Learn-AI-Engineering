import math
import warnings

import numpy as np
import pytest
from solution import entropy, one_query, score_spread, softmax_t


def test_softmax_t_basic_and_stable():
    w = softmax_t(np.array([2.0, 1.0, 1.0]))
    assert w.sum() == pytest.approx(1.0) and w[0] == pytest.approx(math.e / (math.e + 2))
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert softmax_t(np.array([1000.0, 0.0])).tolist() == pytest.approx([1.0, 0.0])
    assert softmax_t(np.array([[1.0, 1.0], [0.0, -np.inf]])).tolist() == [[0.5, 0.5], [1.0, 0.0]]


def test_temperature():
    scores = np.array([2.0, 1.0, 0.0])
    cold, warm = softmax_t(scores, 0.1), softmax_t(scores, 100.0)
    assert cold[0] > 0.99 and np.allclose(warm, 1 / 3, atol=0.01)
    with pytest.raises(ValueError):
        softmax_t(scores, 0)


def test_one_query_by_hand():
    q = np.array([2.0, 0.0, 0.0, 0.0])                     # sqrt(4) = 2, so the scores are just K[:, 0]
    K = np.array([[2.0, 0, 0, 0], [1.0, 0, 0, 0], [1.0, 0, 0, 0]])
    V = np.array([[10.0], [20.0], [30.0]])
    w, out = one_query(q, K, V)
    assert w.shape == (3,) and out.shape == (1,)
    assert w.round(2).tolist() == [0.58, 0.21, 0.21]
    assert out[0] == pytest.approx(16.36, abs=0.01)


def test_entropy():
    assert entropy([1.0, 0.0, 0.0]) == 0.0
    assert entropy(np.full(8, 1 / 8)) == pytest.approx(math.log(8))
    assert 0 < entropy([0.58, 0.21, 0.21]) < math.log(3)


def test_score_spread_grows_without_scaling():
    for d in (4, 64, 256):
        raw, scaled = score_spread(d)
        assert raw == pytest.approx(scaled * math.sqrt(d))
        assert 0.9 < scaled < 1.1
    assert score_spread(256)[0] > 6 * score_spread(4)[0]
    assert score_spread(16, seed=1) == score_spread(16, seed=1)

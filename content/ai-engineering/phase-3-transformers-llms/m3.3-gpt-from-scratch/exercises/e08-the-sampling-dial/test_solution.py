import warnings

import numpy as np
import pytest
from solution import draw, probabilities, repeat_share, top_k, top_p

LOGITS = np.array([2.0, 1.0, 0.5, 0.5, -1.0])


def test_probabilities_and_temperature():
    p = probabilities(LOGITS)
    assert p.sum() == pytest.approx(1) and np.argmax(p) == 0
    cold, hot = probabilities(LOGITS, 0.2), probabilities(LOGITS, 50)
    assert cold[0] > 0.9 and hot.max() - hot.min() < 0.05
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert probabilities(np.array([1000.0, 999.0]))[0] == pytest.approx(1 / (1 + np.exp(-1)))


def test_greedy_and_bad_temperature():
    assert probabilities(LOGITS, 0).tolist() == [1, 0, 0, 0, 0]
    assert probabilities(np.array([1.0, 3.0, 3.0]), 0).tolist() == [0, 1, 0]
    with pytest.raises(ValueError):
        probabilities(LOGITS, -1)


def test_top_k():
    p = np.array([0.1, 0.4, 0.2, 0.2, 0.1])
    assert top_k(p, 2).tolist() == pytest.approx([0, 2 / 3, 1 / 3, 0, 0])
    assert top_k(p, 1).tolist() == [0, 1, 0, 0, 0]
    assert top_k(p, 99).tolist() == pytest.approx(p.tolist())
    with pytest.raises(ValueError):
        top_k(p, 0)


def test_top_p():
    p = np.array([0.1, 0.5, 0.25, 0.15])
    assert top_p(p, 0.7).tolist() == pytest.approx([0, 2 / 3, 1 / 3, 0])
    assert top_p(p, 0.75).tolist() == pytest.approx([0, 2 / 3, 1 / 3, 0])
    assert top_p(p, 0.1).tolist() == [0, 1, 0, 0]
    assert top_p(p, 1.0).tolist() == pytest.approx(p.tolist())
    with pytest.raises(ValueError):
        top_p(p, 0)


def test_draw_is_repeatable_and_fair():
    p = np.array([0.2, 0.5, 0.3])
    a = [draw(p, np.random.default_rng(5)) for _ in range(3)]
    assert a[0] == a[1] == a[2]
    rng = np.random.default_rng(0)
    counts = [0, 0, 0]
    for _ in range(3000):
        counts[draw(p, rng)] += 1
    assert [round(c / 3000, 1) for c in counts] == [0.2, 0.5, 0.3]
    assert draw(np.array([0.0, 1.0, 0.0]), np.random.default_rng(1)) == 1


def test_repeat_share():
    loop = [5, 6, 7] * 6
    assert repeat_share(loop) == pytest.approx(13 / 16)
    assert repeat_share(list(range(20))) == 0.0
    assert repeat_share([1, 2]) == 0.0
    assert repeat_share([1, 1, 1, 1], n=1) == 0.75

import math

import numpy as np
import pytest
from solution import bigram_counts, bigram_loss, bigram_probs, greedy_continue

TEXT = [0, 1, 2, 0, 1, 2, 0, 1, 3]          # 0 = "the", 1 = "market", 2 = "opens", 3 = "closes"


def test_counts():
    c = bigram_counts(TEXT, 4)
    assert c.shape == (4, 4) and c.sum() == len(TEXT) - 1
    assert c[0, 1] == 3 and c[1, 2] == 2 and c[1, 3] == 1 and c[2, 0] == 2 and c[3].sum() == 0
    assert bigram_counts([2], 4).sum() == 0
    with pytest.raises(ValueError):
        bigram_counts([0, 4], 4)


def test_probs_with_smoothing():
    p = bigram_probs(bigram_counts(TEXT, 4), alpha=1.0)
    assert np.allclose(p.sum(axis=1), 1)
    assert p[1].tolist() == pytest.approx([1 / 7, 1 / 7, 3 / 7, 2 / 7])
    assert p[3].tolist() == pytest.approx([0.25] * 4)


def test_probs_without_smoothing():
    p = bigram_probs(bigram_counts(TEXT, 4), alpha=0.0)
    assert p[0].tolist() == [0.0, 1.0, 0.0, 0.0]
    assert p[1].tolist() == pytest.approx([0, 0, 2 / 3, 1 / 3])
    assert p[3].tolist() == pytest.approx([0.25] * 4)


def test_loss():
    p = bigram_probs(bigram_counts(TEXT, 4), alpha=0.0)
    expected = -(3 * math.log(1.0) + 2 * math.log(2 / 3) + math.log(1 / 3) + 2 * math.log(1.0)) / 8
    assert bigram_loss(p, TEXT) == pytest.approx(expected)
    with pytest.raises(ValueError):
        bigram_loss(p, [1])


def test_unseen_pairs():
    train = bigram_probs(bigram_counts(TEXT, 4), alpha=0.0)
    smooth = bigram_probs(bigram_counts(TEXT, 4), alpha=1.0)
    new_text = [0, 2, 0]
    assert bigram_loss(train, new_text) == math.inf
    assert math.isfinite(bigram_loss(smooth, new_text))
    assert bigram_loss(smooth, new_text) < math.log(4) + 1


def test_greedy_goes_in_circles():
    p = bigram_probs(bigram_counts(TEXT, 4), alpha=1.0)
    assert greedy_continue(p, 0, 6) == [0, 1, 2, 0, 1, 2, 0]
    assert greedy_continue(p, 3, 1) == [3, 0]
    assert greedy_continue(p, 2, 0) == [2]

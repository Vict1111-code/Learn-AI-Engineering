import math

import numpy as np
import pytest
from solution import mean_over_examples, mean_over_tokens, token_losses, weights


def log_softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    return x - np.log(np.exp(x).sum(axis=-1, keepdims=True))


def test_losses_by_hand():
    lp = np.log(np.array([[[0.5, 0.25, 0.25], [0.1, 0.1, 0.8]]]))
    got = token_losses(lp, np.array([[0, 2]]))
    assert got[0].tolist() == pytest.approx([math.log(2), -math.log(0.8)])


def test_minus_one_is_never_read():
    lp = np.log(np.array([[[0.98, 0.01, 0.01], [0.98, 0.01, 0.01]]]))
    got = token_losses(lp, np.array([[-1, 0]]))
    assert got[0, 0] == 0.0, "a -1 label must give 0, not the loss of the last token"
    assert got[0, 1] == pytest.approx(-math.log(0.98))


def test_the_two_means_differ():
    losses = np.array([[1.0, 1.0, 1.0, 1.0], [5.0, 0.0, 0.0, 0.0]])
    labels = np.array([[7, 7, 7, 7], [7, -1, -1, -1]])
    assert mean_over_tokens(losses, labels) == pytest.approx(9 / 5)
    assert mean_over_examples(losses, labels) == pytest.approx(3.0)


def test_empty_rows_are_left_out():
    losses = np.array([[2.0, 4.0], [9.0, 9.0]])
    labels = np.array([[1, 1], [-1, -1]])
    assert mean_over_examples(losses, labels) == pytest.approx(3.0)
    assert mean_over_tokens(losses, labels) == pytest.approx(3.0)
    assert weights(labels) == pytest.approx([1.0, 0.0])


def test_nothing_counts():
    labels = np.full((2, 3), -1)
    with pytest.raises(ValueError):
        mean_over_tokens(np.zeros((2, 3)), labels)
    with pytest.raises(ValueError):
        mean_over_examples(np.zeros((2, 3)), labels)


def test_one_long_answer_gets_the_weight():
    labels = np.full((8, 900), -1)
    labels[0, :] = 3
    labels[1:, :10] = 3
    w = weights(labels)
    assert w[0] == pytest.approx(900 / 970) and sum(w) == pytest.approx(1.0)


def test_a_whole_batch():
    rng = np.random.default_rng(0)
    lp = log_softmax(rng.normal(size=(3, 5, 11)))
    labels = rng.integers(0, 11, size=(3, 5))
    labels[1, 2:] = -1
    losses = token_losses(lp, labels)
    by_hand = [-lp[r, j, labels[r, j]] for r in range(3) for j in range(5) if labels[r, j] >= 0]
    assert mean_over_tokens(losses, labels) == pytest.approx(np.mean(by_hand))
    assert (losses >= 0).all()

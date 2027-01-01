import math

import numpy as np
import pytest
from solution import next_probs, one_hot, rnn_forward, sequence_loss

V, D, H = 5, 3, 4
rng = np.random.default_rng(7)
E = rng.normal(size=(V, D))
Wx = rng.normal(size=(D, H)) * 0.5
Wh = rng.normal(size=(H, H)) * 0.5
b = rng.normal(size=H) * 0.1
Wy = rng.normal(size=(H, V))
by = rng.normal(size=V) * 0.1


def test_a_lookup_is_a_matrix_product():
    ids = [3, 0, 3, 4]
    M = one_hot(ids, V)
    assert M.shape == (4, V) and M.sum(axis=1).tolist() == [1.0] * 4
    assert np.allclose(M @ E, E[ids])


def test_first_state_by_hand():
    h = rnn_forward([2], E, Wx, Wh, b)
    assert h.shape == (1, H)
    assert np.allclose(h[0], np.tanh(E[2] @ Wx + b))


def test_the_same_weights_at_every_step():
    states = rnn_forward([1, 2, 3], E, Wx, Wh, b)
    assert states.shape == (3, H)
    assert np.allclose(states[2], np.tanh(E[3] @ Wx + states[1] @ Wh + b))
    assert np.allclose(rnn_forward([3], E, Wx, Wh, b, h0=states[1])[0], states[2])


def test_empty_input():
    assert rnn_forward([], E, Wx, Wh, b).shape == (0, H)


def test_probabilities_and_temperature():
    h = rnn_forward([1, 4], E, Wx, Wh, b)[-1]
    p = next_probs(h, Wy, by)
    assert p.shape == (V,) and p.sum() == pytest.approx(1.0) and (p > 0).all()
    cold, hot = next_probs(h, Wy, by, 0.5), next_probs(h, Wy, by, 5.0)
    assert cold.max() > p.max() > hot.max()
    greedy = next_probs(h, Wy, by, 0)
    assert greedy.tolist().count(1.0) == 1 and int(np.argmax(greedy)) == int(np.argmax(p))


def test_large_scores_do_not_overflow():
    p = next_probs(np.ones(H), np.full((H, V), 400.0), np.arange(V, dtype=float))
    assert np.isfinite(p).all() and p.sum() == pytest.approx(1.0)


def test_zero_weights_give_the_guessing_loss():
    zero = [np.zeros_like(a) for a in (E, Wx, Wh, b, Wy, by)]
    assert sequence_loss([0, 1, 2, 3, 4, 0], *zero) == pytest.approx(math.log(V))


def test_sequence_loss_by_hand_and_errors():
    ids = [0, 3, 1]
    states = rnn_forward(ids, E, Wx, Wh, b)
    want = -(math.log(next_probs(states[0], Wy, by)[3]) + math.log(next_probs(states[1], Wy, by)[1])) / 2
    assert sequence_loss(ids, E, Wx, Wh, b, Wy, by) == pytest.approx(want)
    with pytest.raises(ValueError):
        sequence_loss([2], E, Wx, Wh, b, Wy, by)

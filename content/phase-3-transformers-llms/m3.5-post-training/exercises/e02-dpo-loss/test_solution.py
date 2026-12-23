import warnings

import numpy as np
import pytest
from solution import dpo_gradient, dpo_loss, log_sigmoid, sequence_logprob, train_table

rng = np.random.default_rng(0)


def test_sequence_logprob():
    logits = np.log(np.array([[[0.5, 0.5], [0.9, 0.1], [0.2, 0.8]]]))
    tokens, mask = np.array([[0, 1, 1]]), np.array([[0, 1, 1]])
    assert sequence_logprob(logits, tokens, mask) == pytest.approx([np.log(0.1) + np.log(0.8)])
    big = np.array([[[1000.0, 0.0]]])
    assert sequence_logprob(big, np.array([[0]]), np.ones((1, 1))) == pytest.approx([0.0])
    assert sequence_logprob(rng.normal(size=(4, 6, 9)), rng.integers(0, 9, (4, 6)), np.zeros((4, 6))).tolist() == [0] * 4


def test_log_sigmoid():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        got = log_sigmoid(np.array([-1000.0, 0.0, 1000.0, 2.0]))
    assert got == pytest.approx([-1000.0, np.log(0.5), 0.0, -np.log1p(np.exp(-2.0))])


def test_dpo_loss():
    loss, good, bad = dpo_loss(np.array([-10.0]), np.array([-12.0]), np.array([-11.0]), np.array([-11.0]), 0.5)
    assert good == pytest.approx([0.5]) and bad == pytest.approx([-0.5])
    assert loss == pytest.approx(-np.log(1 / (1 + np.exp(-1.0))))
    same = rng.normal(size=5)
    assert dpo_loss(same, same - 1, same, same - 1, 0.1)[0] == pytest.approx(np.log(2))


def test_dpo_gradient_matches_finite_differences():
    pg, pb, rg, rb = rng.normal(size=(4, 6)) * 3
    d_good, d_bad = dpo_gradient(pg, pb, rg, rb, 0.3)
    eps = 1e-6
    for i in range(6):
        e = np.zeros(6)
        e[i] = eps
        assert d_good[i] == pytest.approx((dpo_loss(pg + e, pb, rg, rb, 0.3)[0] - dpo_loss(pg - e, pb, rg, rb, 0.3)[0]) / (2 * eps), abs=1e-7)
        assert d_bad[i] == pytest.approx((dpo_loss(pg, pb + e, rg, rb, 0.3)[0] - dpo_loss(pg, pb - e, rg, rb, 0.3)[0]) / (2 * eps), abs=1e-7)
    assert (d_good < 0).all() and (d_bad > 0).all()


def softmax(t):
    e = np.exp(t - t.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def test_train_table_learns_the_preferences():
    pairs = [(0, 1, 2), (0, 1, 3), (1, 3, 0), (1, 2, 0)]
    p = softmax(train_table(pairs, 4, beta=0.5))
    assert p[0].argmax() == 1 and p[0, 1] > 0.5 and p[1, 0] < 0.05
    assert p[0, 2] < 0.25 and p[0, 3] < 0.25


def test_answers_without_preferences_do_not_move_against_each_other():
    t = train_table([(0, 0, 1)], 4, beta=0.5)
    assert t[0, 2] == pytest.approx(t[0, 3]) and t[0, 0] > 0 > t[0, 1]


def test_beta_is_the_leash():
    pairs = [(0, 0, 1)] * 3 + [(1, 2, 3)]
    kl = []
    for beta in (0.1, 1.0):
        p = softmax(train_table(pairs, 4, beta, steps=3000))
        kl.append(float((p * np.log(p / 0.25)).sum()))
    assert kl[0] > kl[1] + 0.3 and kl[1] > 0

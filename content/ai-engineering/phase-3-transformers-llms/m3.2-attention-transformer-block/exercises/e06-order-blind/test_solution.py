import numpy as np
import pytest
from solution import embed, self_attention, sentence_vector, shuffled_rows_match, tells_apart

rng = np.random.default_rng(3)
D = 8
TABLE = rng.standard_normal((5, D))
WEIGHTS = tuple(rng.standard_normal((D, D)) / np.sqrt(D) for _ in range(3))
ADA, PAYS, MUSA = 1, 2, 3
POS = np.array([[np.sin(p / 10000 ** (2 * (i // 2) / D)) if i % 2 == 0 else np.cos(p / 10000 ** (2 * (i // 2) / D))
                 for i in range(D)] for p in range(6)])


def test_self_attention_shape_and_rows():
    x = TABLE[[ADA, PAYS, MUSA]]
    y = self_attention(x, *WEIGHTS)
    assert y.shape == (3, D)
    wq, wk, wv = np.zeros((D, D)), np.zeros((D, D)), np.eye(D)
    assert np.allclose(self_attention(x, wq, wk, wv), x.mean(axis=0))   # equal scores: every row is the mean


def test_causal_first_token_sees_itself():
    x = TABLE[[ADA, PAYS, MUSA]]
    y = self_attention(x, *WEIGHTS, causal=True)
    assert np.allclose(y[0], x[0] @ WEIGHTS[2])


def test_embed():
    assert np.array_equal(embed([ADA, MUSA], TABLE), TABLE[[ADA, MUSA]])
    assert np.allclose(embed([ADA, MUSA], TABLE, POS), TABLE[[ADA, MUSA]] + POS[:2])


def test_without_positions_order_is_invisible():
    assert not tells_apart([ADA, PAYS, MUSA], [MUSA, PAYS, ADA], TABLE, WEIGHTS)
    assert tells_apart([ADA, PAYS, MUSA], [ADA, PAYS, ADA], TABLE, WEIGHTS)


def test_positions_or_a_causal_mask_reveal_the_order():
    assert tells_apart([ADA, PAYS, MUSA], [MUSA, PAYS, ADA], TABLE, WEIGHTS, positions=POS)
    assert tells_apart([ADA, PAYS, MUSA], [MUSA, PAYS, ADA], TABLE, WEIGHTS, causal=True)


def test_shuffled_rows():
    x = rng.standard_normal((5, D))
    assert shuffled_rows_match(x, [4, 2, 0, 1, 3], WEIGHTS)
    assert shuffled_rows_match(x, [0, 1, 2, 3, 4], WEIGHTS)
    assert sentence_vector([ADA, PAYS], TABLE, WEIGHTS).shape == (D,)

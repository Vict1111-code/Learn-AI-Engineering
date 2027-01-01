import numpy as np
import pytest
from solution import cut_at_stop, distinct_n, repeated_ngram_share, repetition_penalty

# A tiny invented "model": the next token depends only on the last one, and it loves a loop 1 -> 2 -> 3 -> 1.
TABLE = np.array([
    [0.0, 3.0, 0.5, 0.2, 0.1, 0.0],
    [0.0, 0.1, 3.0, 0.4, 2.5, 0.0],
    [0.0, 0.2, 0.1, 3.0, 0.3, 2.6],
    [0.0, 3.0, 0.2, 0.1, 2.4, 0.5],
    [0.0, 0.5, 0.4, 0.3, 0.1, 2.0],
    [0.0, 2.0, 1.0, 0.9, 0.8, 0.1],
])


def greedy(n, penalty=None):
    tokens = [0]
    for _ in range(n):
        logits = TABLE[tokens[-1]]
        if penalty:
            logits = repetition_penalty(logits, tokens[-4:], penalty)
        tokens.append(int(np.argmax(logits)))
    return tokens


def test_penalty_moves_both_signs_down():
    got = repetition_penalty(np.array([2.0, -1.0, 0.5, 3.0]), [0, 1, 1], 2.0)
    assert got.tolist() == [1.0, -2.0, 0.5, 3.0]


def test_penalty_does_not_change_the_input():
    logits = np.array([1.0, 2.0])
    repetition_penalty(logits, [1], 1.5)
    assert logits.tolist() == [1.0, 2.0]
    with pytest.raises(ValueError):
        repetition_penalty(logits, [1], 0)


def test_repeats_and_distinct():
    tokens = [1, 2, 3, 1, 2, 3, 1, 2]
    assert repeated_ngram_share(tokens, 2) == pytest.approx(4 / 7)
    assert distinct_n(tokens, 2) == pytest.approx(3 / 7)
    assert repeated_ngram_share([5, 6], 3) == 0.0 and distinct_n([], 1) == 0.0
    assert repeated_ngram_share(np.array([4, 4, 4]), 1) == pytest.approx(2 / 3)


def test_greedy_loops_and_the_penalty_helps():
    plain, fixed = greedy(30), greedy(30, penalty=1.5)
    assert repeated_ngram_share(plain, 3) > 0.85
    assert repeated_ngram_share(fixed, 3) < repeated_ngram_share(plain, 3)
    assert distinct_n(fixed, 2) > distinct_n(plain, 2)


def test_stop_sequences():
    text = "Your bus leaves at 6 am.\nUser: and tomorrow?"
    assert cut_at_stop(text, ["\nUser:", "<|end|>"]) == ("Your bus leaves at 6 am.", True)
    assert cut_at_stop("a b STOP c END", ["END", "STOP"]) == ("a b ", True), "the earliest stop wins"
    assert cut_at_stop("nothing here", ["END", ""]) == ("nothing here", False)

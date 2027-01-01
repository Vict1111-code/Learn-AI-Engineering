import numpy as np
import pytest
from solution import build_vocabulary, count_matrix, preprocess, search

STOP = {"a", "an", "the", "is", "my", "to", "of", "and", "i", "do", "how", "when", "what", "for", "in", "on"}

NOTES = [
    "How to register a new member at the cooperative office.",
    "Payments arrive on the 5th of every month. Late payments arrive on the 10th.",
    "Lost your card? Report the lost card at the office and we block it.",
    "Fertiliser orders open in March. Orders close in April.",
]


def test_preprocess():
    assert preprocess("Payments ARRIVE on the 5th!", STOP) == ["payment", "arrive", "5th"]
    assert preprocess("I'm registering... members, bus, ordered", STOP) == ["m", "register", "member", "bus", "order"]
    assert preprocess("", STOP) == []


def test_stemming_keeps_three_letters():
    assert preprocess("bus uses sing reds", set()) == ["bus", "uses", "sing", "red"]   # "uses" would keep only 2 letters


def test_vocabulary_keeps_the_most_frequent_in_alphabetical_order():
    tokens = [preprocess(n, STOP) for n in NOTES]
    vocab = build_vocabulary(tokens, 4)
    assert vocab == ["arrive", "at", "card", "lost"]   # seven words occur twice; the alphabet breaks the tie
    assert len(build_vocabulary(tokens, 1000)) == len({t for ts in tokens for t in ts})


def test_count_matrix():
    m = count_matrix([["a", "b", "a"], ["c"], []], ["a", "b"])
    assert m.shape == (3, 2)
    assert m.tolist() == [[2, 1], [0, 0], [0, 0]]


def test_search_finds_shared_words():
    tokens = [preprocess(n, STOP) for n in NOTES]
    vocab = build_vocabulary(tokens, 50)
    res = search("When do my payments arrive?", NOTES, STOP, vocab, 2)
    assert res[0][0] == 1 and res[0][1] == pytest.approx(0.7845, abs=1e-4)
    assert res[1][1] == 0.0
    res = search("I lost my card", NOTES, STOP, vocab, 1)
    assert res == [(2, pytest.approx(0.7303, abs=1e-4))]


def test_no_shared_word_means_no_match():
    tokens = [preprocess(n, STOP) for n in NOTES]
    vocab = build_vocabulary(tokens, 50)
    res = search("my money never came", NOTES, STOP, vocab, 4)
    assert [s for _, s in res] == [0.0, 0.0, 0.0, 0.0]
    assert [i for i, _ in res] == [0, 1, 2, 3]

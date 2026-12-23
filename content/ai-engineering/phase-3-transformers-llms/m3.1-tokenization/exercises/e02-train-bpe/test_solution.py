import random

import pytest
from solution import build_vocab, decode, encode, train

TEXT = "the farmer sells maize. the farmer buys rice. the market is near the river. " * 3
MERGES = train(TEXT, 300)


def test_on_paper():
    # "aa" occurs most often. Then (a, b) and (256, a) both occur twice, and the smaller pair wins
    merges = train("aaabdaaabac", 259)
    assert merges == [(97, 97), (97, 98), (256, 257)]
    assert encode("aaabdaaabac", merges) == [258, 100, 258, 97, 99]


def test_equal_counts_take_the_smaller_pair():
    assert train("xyxy.abab", 257) == [(97, 98)]


def test_number_of_merges():
    assert len(MERGES) == 44 and train(TEXT, 256) == []
    with pytest.raises(ValueError):
        train(TEXT, 100)


def test_stops_when_nothing_repeats():
    assert train("abcdefg", 1000) == [] and train("", 1000) == []
    assert len(train("abab", 1000)) == 1


def test_vocab():
    vocab = build_vocab(MERGES)
    assert len(vocab) == 300 and vocab[65] == b"A"
    assert all(vocab[256 + i] == vocab[a] + vocab[b] for i, (a, b) in enumerate(MERGES))
    assert b"the " in vocab.values()


def test_encoding_the_training_text_is_shorter():
    assert len(encode(TEXT, MERGES)) < len(TEXT) / 2


def test_the_learned_order_decides():
    # "bc" was learned before "ab": in "abc" it must win, although "ab" comes first
    merges = [(98, 99), (97, 98)]
    assert encode("abc", merges) == [97, 256] and encode("abab", merges) == [257, 257]


def test_merges_can_build_on_merges():
    assert encode("abcd", [(97, 98), (99, 100), (256, 257)]) == [258]


def test_a_thousand_texts_come_back():
    r = random.Random(0)
    pieces = list("abc the 123.,!?\n\t") + ["the ", "farmer", "é", "ọ́", "₦", "🙂", "你", "م", "\u200d", "maize"]
    for _ in range(1000):
        text = "".join(r.choice(pieces) for _ in range(r.randint(0, 25)))
        assert decode(encode(text, MERGES), MERGES) == text


def test_short_texts():
    assert encode("", MERGES) == [] and decode([], MERGES) == "" and encode("Z", MERGES) == [90]


def test_decode_handles_broken_and_unknown_input():
    assert decode([226, 130], MERGES) == "\ufffd"
    with pytest.raises(ValueError):
        decode([300], MERGES)

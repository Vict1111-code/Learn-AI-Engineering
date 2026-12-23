import numpy as np
import pytest
from solution import build_vocab, encode, negative_distribution, skipgram_pairs, tokenize


def test_tokenize():
    assert tokenize("The farmer's MAIZE, 20 bags (twenty-one?)") == ["the", "farmer's", "maize", "bags", "twenty-one"]
    assert tokenize("'quoted' - dash -- well-") == ["quoted", "dash", "well"]
    assert tokenize("  42 ... ") == []


def test_vocab_order():
    v = build_vocab("b b a a c d d d".split(), min_count=2)
    assert v == {"<unk>": 0, "d": 1, "a": 2, "b": 3}
    assert list(v.values()) == [0, 1, 2, 3]


def test_vocab_does_not_depend_on_the_order_of_the_text():
    assert build_vocab("x y z y".split(), 1) == build_vocab("z y y x".split(), 1)


def test_encode():
    assert encode(["d", "zebra", "a"], {"<unk>": 0, "d": 1, "a": 2}) == [1, 0, 2]


def test_pairs():
    assert skipgram_pairs([1, 2, 3], 1) == [(1, 2), (2, 1), (2, 3), (3, 2)]
    assert skipgram_pairs([1, 2, 3], 2) == [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]
    assert skipgram_pairs([5], 3) == []


def test_unknown_words_keep_their_place():
    assert skipgram_pairs([1, 0, 3], 1) == []
    assert skipgram_pairs([1, 0, 3], 2) == [(1, 3), (3, 1)]


def test_a_repeated_word_is_its_own_neighbour():
    assert skipgram_pairs([4, 4], 1) == [(4, 4), (4, 4)]


def test_negative_distribution():
    p = negative_distribution([1000, 16, 81])
    assert p == pytest.approx([0, 8 / 35, 27 / 35]) and isinstance(p, np.ndarray)


def test_rare_words_get_more_than_their_share():
    p = negative_distribution([0, 1, 9999])
    assert p[1] > 1 / 10000

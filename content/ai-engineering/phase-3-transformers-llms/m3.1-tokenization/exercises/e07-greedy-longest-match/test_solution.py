import pytest
from solution import fertility, fewest_pieces, greedy_tokenize, tokenize_text, whole_word_share

VOCAB = {"straw", "berry", "st", "raw", "la", "gos", "lagos", "ọjà", "oj", "à"}


def test_greedy_takes_the_longest_piece():
    assert greedy_tokenize("strawberry", VOCAB) == ["straw", "berry"]
    assert greedy_tokenize("lagos", VOCAB) == ["lagos"]
    assert greedy_tokenize("lagoon", VOCAB) == ["la", "g", "o", "o", "n"]


def test_nothing_is_lost():
    for word in ("ọjà", "₦500", "🙂x", "zzz"):
        assert "".join(greedy_tokenize(word, VOCAB)) == word
    assert greedy_tokenize("", VOCAB) == []
    assert greedy_tokenize("abc", set()) == ["a", "b", "c"]


def test_tokenize_text():
    assert tokenize_text("  strawberry lagos\nọjà ", VOCAB) == ["straw", "berry", "lagos", "ọjà"]
    assert tokenize_text("", VOCAB) == []


def test_fertility_and_whole_words():
    texts = ["strawberry lagos", "ọjà zz"]
    assert fertility(texts, VOCAB) == pytest.approx((2 + 1 + 1 + 2) / 4)
    assert whole_word_share(texts, VOCAB) == pytest.approx(2 / 4)
    assert fertility([" "], VOCAB) == 0.0 and whole_word_share([], VOCAB) == 0.0


def test_greedy_is_not_always_best():
    vocab = {"ab", "abc", "cde"}
    assert greedy_tokenize("abcde", vocab) == ["abc", "d", "e"]
    assert fewest_pieces("abcde", vocab) == 2


def test_fewest_pieces_edges():
    assert fewest_pieces("", VOCAB) == 0
    assert fewest_pieces("strawberry", VOCAB) == 2
    assert fewest_pieces("xyz", VOCAB) == 3
    for word in ("strawberry", "lagoon", "stlagos"):
        assert fewest_pieces(word, VOCAB) <= len(greedy_tokenize(word, VOCAB))

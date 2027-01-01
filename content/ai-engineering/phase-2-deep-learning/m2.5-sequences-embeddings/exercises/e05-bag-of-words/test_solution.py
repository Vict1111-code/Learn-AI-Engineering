import numpy as np
from solution import bag_of_words, binary, clean, drop_stop_words, stem


def test_clean_lowers_and_splits_on_punctuation():
    assert clean("Yam PRICE, up!!") == ["yam", "price", "up"]
    assert clean("rain...rain?tomorrow") == ["rain", "rain", "tomorrow"]
    assert clean("  \n ") == []


def test_apostrophes_and_hyphens_split_too():
    assert clean("don't spray-it") == ["don", "t", "spray", "it"]


def test_stop_words_keep_the_order():
    assert drop_stop_words(["the", "price", "of", "the", "yam"], {"the", "of"}) == ["price", "yam"]
    assert drop_stop_words([], {"a"}) == []


def test_the_small_stemmer():
    assert [stem(w) for w in ("planting", "rains", "sprayed", "tomatoes", "gas", "bus", "sing", "red")] == [
        "plant", "rain", "spray", "tomato", "gas", "bus", "sing", "red"]
    assert stem("pests") == "pest"            # "es" does not fit, "s" does: only the first ending that fits is tried
    assert stem("maize") == "maize"


def test_bag_of_words_counts_and_sorts_the_columns():
    docs = [["yam", "price", "yam"], ["rain", "price"], ["pest", "rain", "rain"]]
    vocab, M = bag_of_words(docs, 10)
    assert vocab == ["pest", "price", "rain", "yam"]
    assert M.shape == (3, 4)
    assert M.tolist() == [[0, 1, 0, 2], [0, 1, 1, 0], [1, 0, 2, 0]]


def test_max_features_keeps_the_most_frequent_with_alphabetical_ties():
    docs = [["b", "b", "c", "a"], ["c", "d", "a"]]      # a 2, b 2, c 2, d 1
    vocab, M = bag_of_words(docs, 2)
    assert vocab == ["a", "b"]
    assert M.tolist() == [[1, 2], [1, 0]]


def test_order_is_lost():
    a = clean("Musa sold maize to Ada")
    b = clean("Ada sold maize to Musa")
    _, M = bag_of_words([a, b], 10)
    assert M[0].tolist() == M[1].tolist()


def test_binary_and_empty_documents():
    vocab, M = bag_of_words([["rain", "rain"], []], 5)
    assert vocab == ["rain"] and M.tolist() == [[2], [0]]
    B = binary(M)
    assert B.tolist() == [[1], [0]]
    assert np.issubdtype(B.dtype, np.integer)

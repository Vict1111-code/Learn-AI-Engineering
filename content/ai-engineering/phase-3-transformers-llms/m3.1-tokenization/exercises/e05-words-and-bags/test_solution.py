import numpy as np
import pytest
from solution import bag_of_words, build_vocab, encode_words, unknown_rate, word_tokens

JANUARY = [
    "Transfer failed, please reverse my transfer",
    "My card is blocked",
    "transfer failed again!!",
    "Please unblock my card",
]


def test_word_tokens():
    assert word_tokens("Transfer failed, please!") == ["transfer", "failed", "please"]
    assert word_tokens("Transfer failed", lower=False) == ["Transfer", "failed"]
    assert word_tokens("₦5,000 sent to Ọlá") == ["5", "000", "sent", "to", "ọlá"]
    assert word_tokens("  ...  ") == []


def test_build_vocab_orders_by_count_then_alphabet():
    vocab = build_vocab(JANUARY, 4)
    assert vocab == {"<unk>": 0, "my": 1, "transfer": 2, "card": 3, "failed": 4}


def test_build_vocab_takes_all_when_there_are_few_words():
    vocab = build_vocab(["b a", "a"], 10)
    assert vocab == {"<unk>": 0, "a": 1, "b": 2}
    with pytest.raises(ValueError):
        build_vocab(JANUARY, 0)


def test_unknown_words_get_zero():
    vocab = build_vocab(JANUARY, 4)
    assert encode_words("Transfer to Moniepoint failed", vocab) == [2, 0, 0, 4]
    assert encode_words("", vocab) == []


def test_unknown_rate():
    vocab = build_vocab(JANUARY, 4)
    march = ["Transfer to Moniepoint failed", "an biya kudi"]
    assert unknown_rate(march, vocab) == pytest.approx(5 / 7)
    assert unknown_rate(JANUARY, build_vocab(JANUARY, 100)) == 0.0
    assert unknown_rate(["!!!"], vocab) == 0.0


def test_bag_of_words_counts_and_forgets_order():
    vocab = build_vocab(JANUARY, 4)
    bag = bag_of_words(["transfer failed transfer", "failed transfer", "hello"], vocab)
    assert bag.shape == (3, 5)
    assert bag.tolist() == [[0, 0, 2, 0, 1], [0, 0, 1, 0, 1], [1, 0, 0, 0, 0]]
    assert bag_of_words(["a b"], vocab).sum() == 2
    assert np.array_equal(bag_of_words(["Failed transfer"], vocab), bag_of_words(["transfer failed"], vocab))

import pytest
from solution import bytes_per_character, from_ids, merge, pair_counts, to_ids, top_pair


def test_to_ids():
    assert to_ids("Hi!") == [72, 105, 33]
    assert to_ids("₦") == [226, 130, 166] and to_ids("") == []


def test_round_trip():
    for text in ("maize", "ọjọ́ dára", "₦5,000 🙂", "مرحبا", "你好\n\t"):
        assert from_ids(to_ids(text)) == text


def test_broken_bytes_do_not_crash():
    ids = to_ids("a₦")
    assert from_ids(ids[:-1]).startswith("a") and "\ufffd" in from_ids(ids[:-1])
    assert from_ids([255]) == "\ufffd"


def test_bytes_per_character():
    assert bytes_per_character("maize") == 1.0
    assert bytes_per_character("₦₦") == 3.0 and bytes_per_character("aé") == 1.5
    assert bytes_per_character("") == 0.0


def test_pair_counts():
    assert pair_counts([1, 2, 1, 2, 3]) == {(1, 2): 2, (2, 1): 1, (2, 3): 1}
    assert pair_counts([1, 1, 1]) == {(1, 1): 2}
    assert pair_counts([7]) == {} and pair_counts([]) == {}


def test_pair_counts_can_continue():
    counts = pair_counts([1, 2])
    assert pair_counts([1, 2, 3], counts) is counts and counts == {(1, 2): 2, (2, 3): 1}


def test_calls_do_not_share_their_counts():
    pair_counts([1, 2])
    assert pair_counts([3, 4]) == {(3, 4): 1}


def test_merge():
    assert merge([1, 2, 3, 1, 2], (1, 2), 9) == [9, 3, 9]
    assert merge([1, 1, 1], (1, 1), 9) == [9, 1] and merge([1, 1, 1, 1], (1, 1), 9) == [9, 9]
    assert merge([2, 1], (1, 2), 9) == [2, 1] and merge([], (1, 2), 9) == []


def test_merge_leaves_its_input_alone():
    ids = [1, 2, 1, 2]
    merge(ids, (1, 2), 9)
    assert ids == [1, 2, 1, 2]


def test_top_pair():
    assert top_pair({(5, 1): 2, (9, 9): 7}) == (9, 9)
    assert top_pair({(5, 1): 3, (2, 8): 3, (2, 7): 3}) == (2, 7)
    with pytest.raises(ValueError):
        top_pair({})

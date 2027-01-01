import pytest
from solution import shingles, jaccard, near_duplicate_pairs, duplicate_groups


def test_shingles_are_cleaned_character_pieces():
    assert shingles("Hello", 3) == {"hel", "ell", "llo"}
    assert shingles("  HeLLo  ", 3) == shingles("hello", 3)
    assert shingles("a   b", 2) == {"a ", " b"}                 # runs of spaces count as one
    assert shingles("ab", 3) == {"ab"} and shingles("   ", 3) == set()
    with pytest.raises(ValueError):
        shingles("abc", 0)


def test_jaccard():
    assert jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3)
    assert jaccard(set(), set()) == 1.0
    assert jaccard({"a"}, set()) == 0.0


TICKETS = [
    "My token did not load after payment",                     # 0
    "my token did not load after payment!!",                   # 1  a copy with noise
    "I cannot see my meter balance",                           # 2
    "MY TOKEN DID NOT LOAD AFTER PAYMENT",                     # 3  shouted copy of 0
    "I can not see my meter balance.",                         # 4  near copy of 2
    "Where is the nearest office in Kaduna?",                  # 5
]


def test_finds_copies_that_are_not_exact():
    pairs = near_duplicate_pairs(TICKETS, threshold=0.7)
    assert (0, 1) in pairs and (0, 3) in pairs and (1, 3) in pairs and (2, 4) in pairs
    assert all(5 not in p for p in pairs)
    assert pairs == sorted(pairs) and all(i < j for i, j in pairs)


def test_threshold_one_means_the_same_text_after_cleaning():
    assert near_duplicate_pairs(TICKETS, threshold=1.0) == [(0, 3)]


def test_groups_follow_chains_and_take_the_smallest_row_number():
    assert duplicate_groups(6, [(1, 3), (3, 4), (0, 5)]) == [0, 1, 2, 1, 1, 0]
    assert duplicate_groups(3, []) == [0, 1, 2]
    assert duplicate_groups(4, [(2, 3), (0, 3)]) == [0, 1, 0, 0]


def test_end_to_end_groups_for_the_tickets():
    groups = duplicate_groups(len(TICKETS), near_duplicate_pairs(TICKETS, threshold=0.7))
    assert groups == [0, 0, 2, 0, 2, 5]

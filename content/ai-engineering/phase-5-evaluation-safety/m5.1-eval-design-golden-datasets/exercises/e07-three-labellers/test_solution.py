import pytest
from solution import count_table, fleiss_kappa, majority, no_majority

CATS = ["correct", "partial", "wrong"]
LABELS = [
    ["correct", "correct", "correct"],
    ["correct", "correct", "partial"],
    ["wrong", "wrong", "wrong"],
    ["partial", "wrong", "correct"],
    ["wrong", "wrong", "partial"],
    ["correct", "correct", "correct"],
]


def test_count_table():
    table = count_table(LABELS, CATS)
    assert table[0] == [3, 0, 0]
    assert table[3] == [1, 1, 1]
    assert len(table) == 6


def test_count_table_errors():
    with pytest.raises(ValueError):
        count_table([["correct", "wrong"], ["correct"]], CATS)
    with pytest.raises(ValueError):
        count_table([["correct", "maybe"]], CATS)
    with pytest.raises(ValueError):
        count_table([["correct"]], CATS)


def test_fleiss_kappa_value():
    assert fleiss_kappa(LABELS, CATS) == 0.3636


def test_fleiss_kappa_perfect_and_chance():
    same = [["wrong", "wrong"], ["correct", "correct"], ["partial", "partial"]]
    assert fleiss_kappa(same, CATS) == 1.0
    assert fleiss_kappa([["correct"] * 4] * 3, CATS) == 1.0
    split = [["correct", "wrong"], ["wrong", "correct"]]
    assert fleiss_kappa(split, CATS) == -1.0


def test_two_labellers_match_cohen_style_example():
    two = [["correct", "correct"], ["correct", "wrong"], ["wrong", "wrong"], ["correct", "correct"]]
    assert fleiss_kappa(two, CATS) == 0.4667


def test_majority_and_no_majority():
    assert majority(LABELS) == ["correct", "correct", "wrong", None, "wrong", "correct"]
    assert majority([["a", "b"]]) == [None]
    ids = ["q1", "q2", "q3", "q4", "q5", "q6"]
    assert no_majority(ids, LABELS) == ["q4"]

import pytest
from solution import consistency, final_verdict, first_position_rate, naive_win_rate, to_system, win_rate

R = [
    {"id": "q1", "ab": "second", "ba": "first"},   # B both times
    {"id": "q2", "ab": "first", "ba": "first"},    # A then B: position bias
    {"id": "q3", "ab": "first", "ba": "second"},   # A both times
    {"id": "q4", "ab": "second", "ba": "first"},   # B both times
    {"id": "q5", "ab": "tie", "ba": "tie"},
    {"id": "q6", "ab": "first", "ba": "first"},    # position bias
    {"id": "q7", "ab": "second", "ba": "tie"},     # B then tie
    {"id": "q8", "ab": "first", "ba": "first"},    # position bias
]


def test_to_system():
    assert to_system("first", "A", "B") == "A"
    assert to_system("second", "B", "A") == "A"
    assert to_system("tie", "A", "B") == "tie"
    with pytest.raises(ValueError):
        to_system("both", "A", "B")


def test_final_verdict():
    assert [final_verdict(r) for r in R] == ["B", "tie", "A", "B", "tie", "tie", "tie", "tie"]


def test_consistency():
    assert consistency(R) == 0.5


def test_win_rate():
    assert win_rate(R, "B") == 0.562
    assert win_rate(R, "A") == 0.438


def test_first_position_rate():
    # 13 non-tie votes, 9 of them "first"
    assert first_position_rate(R) == 0.692
    assert first_position_rate([{"id": "x", "ab": "tie", "ba": "tie"}]) == 0.5


def test_naive_win_rate():
    # ab order alone: B, A, A, B, tie, A, B, A -> A looks like the winner
    assert naive_win_rate(R, "A") == 0.562
    assert naive_win_rate(R, "B") == 0.438
    assert naive_win_rate(R, "A") > 0.5 > win_rate(R, "A")

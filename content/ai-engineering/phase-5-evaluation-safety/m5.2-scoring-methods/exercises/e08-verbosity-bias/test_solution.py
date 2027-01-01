import pytest
from solution import bias_gap, flips_to_longer, length_penalty_verdict, longer_wins

PAIRS = [
    {"id": "p1", "len_a": 120, "len_b": 40, "judge": "A", "human": "A"},
    {"id": "p2", "len_a": 200, "len_b": 60, "judge": "A", "human": "B"},
    {"id": "p3", "len_a": 50, "len_b": 180, "judge": "B", "human": "tie"},
    {"id": "p4", "len_a": 90, "len_b": 80, "judge": "B", "human": "B"},
    {"id": "p5", "len_a": 70, "len_b": 70, "judge": "A", "human": "B"},
    {"id": "p6", "len_a": 40, "len_b": 160, "judge": "B", "human": "A"},
    {"id": "p7", "len_a": 100, "len_b": 30, "judge": "tie", "human": "B"},
]


def test_longer_wins_for_the_judge():
    assert longer_wins(PAIRS, "judge") == 0.8


def test_longer_wins_for_the_human():
    assert longer_wins(PAIRS, "human") == 0.2
    assert bias_gap(PAIRS) == 0.6


def test_longer_wins_edge_cases():
    assert longer_wins([], "judge") == 0.0
    assert longer_wins([PAIRS[4]], "judge") == 0.0
    with pytest.raises(ValueError):
        longer_wins(PAIRS, "model")


def test_flips_to_longer():
    assert flips_to_longer(PAIRS) == ["p2", "p3", "p6"]


def test_length_penalty_verdict():
    assert length_penalty_verdict(PAIRS[1]) == "tie"
    assert length_penalty_verdict(PAIRS[3]) == "B"
    assert length_penalty_verdict(PAIRS[4]) == "A"
    assert length_penalty_verdict(PAIRS[6]) == "tie"
    assert length_penalty_verdict({"id": "x", "len_a": 30, "len_b": 100, "judge": "A", "human": "A"}) == "A"
    assert length_penalty_verdict(PAIRS[0], max_ratio=4) == "A"

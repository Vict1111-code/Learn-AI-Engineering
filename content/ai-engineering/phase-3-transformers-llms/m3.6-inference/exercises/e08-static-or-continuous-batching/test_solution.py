import pytest
from solution import continuous_batching, static_batching, summary

LENGTHS = [5, 400, 20, 8, 300, 12, 6, 50, 9, 200, 15, 7]


def test_static_by_hand():
    assert static_batching([3, 1, 2, 4], 2) == [3, 1, 5, 7]


def test_continuous_by_hand():
    assert continuous_batching([3, 1, 2, 4], 2) == [3, 1, 3, 7]


def test_one_slot_is_the_same_both_ways():
    assert static_batching([2, 3, 1], 1) == continuous_batching([2, 3, 1], 1) == [2, 5, 6]


def test_equal_lengths_are_the_same_both_ways():
    same = [10] * 9
    assert static_batching(same, 4) == continuous_batching(same, 4)


def test_continuous_wins_on_mixed_traffic():
    s = summary(LENGTHS, static_batching(LENGTHS, 4), 4)
    c = summary(LENGTHS, continuous_batching(LENGTHS, 4), 4)
    assert s["steps"] == 900 and c["steps"] == 400
    assert c["mean_finish"] < s["mean_finish"] / 2
    assert c["throughput"] == pytest.approx(1032 / 400) and s["busy"] < 0.5 < c["busy"]


def test_summary_by_hand():
    assert summary([3, 1, 2, 4], [3, 1, 3, 7], 2) == {"steps": 7, "mean_finish": 3.5, "throughput": 10 / 7, "busy": 10 / 14}


def test_bad_input():
    for lengths, slots in [([3, 0], 2), ([3], 0)]:
        with pytest.raises(ValueError):
            static_batching(lengths, slots)
        with pytest.raises(ValueError):
            continuous_batching(lengths, slots)

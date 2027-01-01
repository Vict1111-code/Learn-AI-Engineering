import pytest
from solution import all_pairs, best_against_worst, chosen_fell, reward_accuracy


def test_all_pairs_of_one_question():
    assert all_pairs([[5, 4, 4, 1]]) == [(0, 0, 1), (0, 0, 2), (0, 0, 3), (0, 1, 3), (0, 2, 3)]


def test_min_gap_and_ties():
    assert all_pairs([[5, 4, 4, 1]], min_gap=2) == [(0, 0, 3), (0, 1, 3), (0, 2, 3)]
    assert all_pairs([[3, 3]], min_gap=0) == [], "equal scores never make a pair"


def test_the_chosen_one_can_come_second():
    assert all_pairs([[2], [1, 4]]) == [(1, 1, 0)]


def test_best_against_worst():
    ratings = [[5, 4, 4, 1], [2, 5, 5, 2], [3, 3, 3], [4], [1, 2]]
    assert best_against_worst(ratings) == [(0, 0, 3), (1, 1, 0), (4, 1, 0)]
    assert best_against_worst(ratings, min_gap=2) == [(0, 0, 3), (1, 1, 0)]


def test_reward_accuracy():
    got = reward_accuracy([-10, -12, -20], [-30, -11, -25], [-11, -11, -18], [-20, -11, -20])
    assert got == pytest.approx(2 / 3)
    with pytest.raises(ValueError):
        reward_accuracy([], [], [], [])


def test_chosen_fell():
    assert chosen_fell([-10, -12, -20, -5], [-11, -11, -18, -5]) == pytest.approx(0.5)


def test_accuracy_can_be_high_while_the_good_answers_fall():
    ref_good, ref_bad = [-20.0] * 10, [-22.0] * 10
    policy_good = [-21.0] * 10                     # the good answers became less likely
    policy_bad = [-40.0] * 10                      # the bad ones much less likely
    assert reward_accuracy(policy_good, policy_bad, ref_good, ref_bad) == 1.0
    assert chosen_fell(policy_good, ref_good) == 1.0

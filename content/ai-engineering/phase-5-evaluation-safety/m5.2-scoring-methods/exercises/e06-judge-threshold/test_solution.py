import pytest
from solution import auc, best_threshold, evaluate, rates_at

DEV_S = [9, 8, 8, 7, 6, 6, 5, 4, 3, 7, 2, 9]
DEV_Y = [1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1]
TEST_S = [9, 7, 6, 5, 8, 6, 4, 3, 2, 7]
TEST_Y = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]


def test_rates_at():
    assert rates_at(DEV_S, DEV_Y, 7) == (0.8333, 0.8333)
    assert rates_at(DEV_S, DEV_Y, 1) == (1.0, 0.0)
    assert rates_at(DEV_S, DEV_Y, 11) == (0.0, 1.0)


def test_rates_at_errors():
    with pytest.raises(ValueError):
        rates_at([1, 2], [1], 5)
    with pytest.raises(ValueError):
        rates_at([5, 6], [1, 1], 5)


def test_auc():
    assert auc(DEV_S, DEV_Y) == 0.9444
    assert auc([1, 2, 3, 4], [0, 0, 1, 1]) == 1.0
    assert auc([5, 5], [0, 1]) == 0.5


def test_best_threshold_first_on_ties():
    assert best_threshold(DEV_S, DEV_Y) == 6
    assert best_threshold([1, 9], [0, 1]) == 2


def test_evaluate_reports_on_test():
    r = evaluate((DEV_S, DEV_Y), (TEST_S, TEST_Y))
    assert r["threshold"] == 6
    assert r["dev"] == {"tpr": 1.0, "tnr": 0.6667}
    assert r["test"] == {"tpr": 0.75, "tnr": 0.5}
    assert r["test_auc"] == 0.7083


def test_three_thresholds_tie_and_the_first_wins():
    assert best_threshold(DEV_S, DEV_Y, candidates=[8, 7, 6]) == 8
    assert best_threshold(DEV_S, DEV_Y, candidates=[7, 6, 8]) == 7

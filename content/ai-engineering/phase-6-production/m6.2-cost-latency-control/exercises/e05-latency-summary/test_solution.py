import pytest

from solution import meets_slo, percentile, share_slower_than, summary

# 20 chat requests from one afternoon (synthetic): most are quick, two got stuck behind a long reply
DAY = [820, 910, 760, 1040, 880, 950, 700, 1210, 990, 860,
       930, 1100, 780, 840, 9400, 1020, 890, 970, 14800, 1150]


def test_nearest_rank_percentile():
    assert percentile([15, 20, 35, 40, 50], 30) == 20
    assert percentile([15, 20, 35, 40, 50], 40) == 20
    assert percentile([15, 20, 35, 40, 50], 100) == 50
    assert percentile([7], 99) == 7
    assert percentile(DAY, 50) == 930
    assert percentile(DAY, 90) == 1210


def test_summary_of_one_afternoon():
    s = summary(DAY)
    assert s == {"mean": 2050.0, "median": 940.0, "variance": 11967260.0,
                 "std": 3459.4, "p95": 9400.0, "p99": 14800.0}
    assert s["mean"] > 2 * s["median"]            # two slow requests pull the mean up


def test_even_and_odd_medians():
    assert summary([3, 1, 2])["median"] == 2.0
    assert summary([4, 1, 3, 2])["median"] == 2.5
    assert summary([5, 5, 5])["std"] == 0.0


def test_slo_checks():
    assert meets_slo(DAY, 90, 1500)
    assert not meets_slo(DAY, 95, 1500)
    assert meets_slo(DAY, 99, 15000)


def test_share_slower_than():
    assert share_slower_than(DAY, 2000) == 0.1
    assert share_slower_than(DAY, 100) == 1.0
    assert share_slower_than(DAY, 20000) == 0.0


def test_bad_input():
    for f in (lambda: summary([]), lambda: percentile([], 50), lambda: percentile([1], 0),
              lambda: percentile([1], 101), lambda: share_slower_than([], 1)):
        with pytest.raises(ValueError):
            f()

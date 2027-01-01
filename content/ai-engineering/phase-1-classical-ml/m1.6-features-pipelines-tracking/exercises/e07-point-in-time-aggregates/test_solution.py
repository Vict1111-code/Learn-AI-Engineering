import pytest
from solution import group_agg, customer_features


def test_group_agg_min_max_mean_per_crop():
    values = [1200, 950, 1100, 4000, 1400, 3600, 1000]      # naira per bag, one market day
    groups = ["maize", "cassava", "cassava", "yam", "maize", "yam", "maize"]
    out = group_agg(values, groups)
    assert list(out) == ["cassava", "maize", "yam"]
    assert out["cassava"] == pytest.approx({"min": 950.0, "max": 1100.0, "mean": 1025.0, "count": 2})
    assert out["maize"]["mean"] == pytest.approx(1200.0)
    assert isinstance(out["yam"]["min"], float)
    with pytest.raises(ValueError):
        group_agg([1.0], ["a", "b"])


TX = [
    ("ada", 1, 500), ("ada", 20, 1500), ("ada", 29, 1000), ("ada", 30, 9000),   # day 30 is the prediction day
    ("bayo", 3, 200),
    ("chi", 31, 700),                                                            # only in the future
]


def test_only_rows_before_the_cutoff_and_inside_the_window():
    f = customer_features(TX, cutoff=30, window_days=14)
    assert f["ada"] == pytest.approx({"count": 2, "total": 2500.0, "mean": 1250.0, "max": 1500.0, "days_since_last": 1})


def test_a_quiet_customer_keeps_their_history_but_has_zero_recent_activity():
    f = customer_features(TX, cutoff=30, window_days=14)
    assert f["bayo"] == {"count": 0, "total": 0.0, "mean": 0.0, "max": 0.0, "days_since_last": 27}


def test_customers_who_only_appear_later_are_not_there_yet():
    f = customer_features(TX, cutoff=30, window_days=14)
    assert list(f) == ["ada", "bayo"]
    assert "chi" in customer_features(TX, cutoff=32, window_days=14)


def test_the_window_edge_is_included_and_the_cutoff_day_is_not():
    f = customer_features(TX, cutoff=30, window_days=10)      # days 20..29
    assert f["ada"]["count"] == 2
    f = customer_features(TX, cutoff=30, window_days=9)       # days 21..29
    assert f["ada"]["count"] == 1
    with pytest.raises(ValueError):
        customer_features(TX, cutoff=30, window_days=0)


def test_the_input_list_is_not_changed_and_order_does_not_matter():
    shuffled = list(reversed(TX))
    assert customer_features(shuffled, 30, 14) == customer_features(TX, 30, 14)
    assert shuffled == list(reversed(TX))

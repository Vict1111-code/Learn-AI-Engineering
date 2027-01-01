import pytest
from solution import summarise, overlap, verdict


def runs_for(depth, scores, metric="auc"):
    return [{"params": {"max_depth": depth, "seed": s}, "metrics": {metric: x}} for s, x in enumerate(scores)]


# Example 5 of this module: two ranges that overlap
D4 = runs_for(4, [0.680, 0.700, 0.715, 0.720, 0.725, 0.730, 0.725, 0.765])
D8 = runs_for(8, [0.705, 0.710, 0.720, 0.725, 0.730, 0.735, 0.743, 0.780])


def test_summary_per_setting():
    s = summarise(D4 + D8, "max_depth", "auc")
    assert list(s) == [4, 8]
    assert s[4]["n"] == 8 and s[4]["min"] == 0.680 and s[4]["max"] == 0.765
    assert s[8]["mean"] == pytest.approx(0.731)


def test_runs_without_the_param_or_metric_are_skipped_and_nan_is_refused():
    extra = [{"params": {"lr": 0.1}, "metrics": {"auc": 0.9}}, {"params": {"max_depth": 4}, "metrics": {}}]
    assert summarise(D4 + extra, "max_depth", "auc")[4]["n"] == 8
    with pytest.raises(ValueError):
        summarise(runs_for(4, [0.7, float("nan")]), "max_depth", "auc")


def test_overlap():
    assert overlap({"min": 0.68, "max": 0.765}, {"min": 0.705, "max": 0.78})
    assert overlap({"min": 0.1, "max": 0.2}, {"min": 0.2, "max": 0.3})          # touching counts
    assert not overlap({"min": 0.1, "max": 0.2}, {"min": 0.21, "max": 0.3})


def test_overlapping_ranges_are_no_clear_difference_even_if_one_best_run_is_higher():
    assert verdict(D4 + D8, "max_depth", "auc", 4, 8) == "no clear difference"


def test_a_clear_winner_in_either_order():
    d6 = runs_for(6, [0.80, 0.81, 0.82, 0.80, 0.83])
    assert verdict(D4 + d6, "max_depth", "auc", 4, 6) == "6 is better"
    assert verdict(D4 + d6, "max_depth", "auc", 6, 4) == "6 is better"


def test_too_few_seeds_and_lower_is_better():
    few = runs_for(6, [0.90, 0.91])
    assert verdict(D4 + few, "max_depth", "auc", 4, 6) == "not enough seeds"
    assert verdict(D4, "max_depth", "auc", 4, 12) == "not enough seeds"
    small = runs_for("small", [1.0, 1.1, 1.2, 1.05, 1.15], "rmse")
    big = runs_for("big", [1.5, 1.6, 1.4, 1.55, 1.45], "rmse")
    assert verdict(small + big, "max_depth", "rmse", "big", "small", higher_is_better=False) == "small is better"

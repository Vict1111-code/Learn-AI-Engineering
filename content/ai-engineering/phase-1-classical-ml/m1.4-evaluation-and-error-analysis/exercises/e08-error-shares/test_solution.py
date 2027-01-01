import numpy as np
import pytest
from solution import error_share_by_slice, most_confident_errors, over_represented


def test_shares_by_hand():
    y = [1, 0, 1, 0, 1, 0, 0, 0, 1, 1]
    pred = [1, 0, 0, 0, 1, 1, 0, 0, 0, 0]          # wrong at 2, 5, 8, 9
    g = ["north"] * 6 + ["west"] * 4
    r = error_share_by_slice(y, pred, g)
    assert list(r) == ["north", "west"]
    assert r["north"] == {"n": 6, "errors": 2, "row_share": 0.6, "error_share": 0.5}
    assert r["west"]["errors"] == 2 and r["west"]["row_share"] == pytest.approx(0.4)
    assert isinstance(r["west"]["n"], int) and isinstance(r["west"]["error_share"], float)


def test_no_errors_at_all():
    r = error_share_by_slice([1, 0], [1, 0], ["a", "b"])
    assert r["a"]["error_share"] == 0.0 and r["b"]["error_share"] == 0.0
    assert over_represented(r) == []


def test_the_small_region_stands_out():
    rng = np.random.default_rng(0)
    groups = np.array(["north"] * 900 + ["south"] * 600 + ["west"] * 100)
    y = rng.integers(0, 2, 1600)
    acc = np.where(groups == "west", 0.6, 0.85)
    pred = np.where(rng.random(1600) < acc, y, 1 - y)
    r = error_share_by_slice(y, pred, groups)
    assert sum(v["n"] for v in r.values()) == 1600
    assert sum(v["error_share"] for v in r.values()) == pytest.approx(1.0)
    assert over_represented(r) == ["west"]
    assert over_represented(r, min_n=200) == []


def test_over_represented_order_and_ties():
    rep = {"a": {"n": 10, "errors": 3, "row_share": 0.1, "error_share": 0.3},
           "b": {"n": 10, "errors": 3, "row_share": 0.1, "error_share": 0.3},
           "c": {"n": 20, "errors": 4, "row_share": 0.2, "error_share": 0.4},
           "d": {"n": 60, "errors": 0, "row_share": 0.6, "error_share": 0.0}}
    assert over_represented(rep) == ["a", "b", "c"]
    assert over_represented(rep, ratio=2.5) == ["a", "b"]


def test_most_confident_errors():
    y = np.array([0, 1, 0, 1, 0, 1, 1])
    p = np.array([0.95, 0.02, 0.6, 0.9, 0.05, 0.3, 0.02])
    # wrong: 0 (said 1, conf .95), 1 (said 0, conf .98), 2 (said 1, .6), 5 (said 0, .7), 6 (said 0, .98)
    assert most_confident_errors(y, p, 3) == [1, 6, 0]
    assert most_confident_errors(y, p, 10) == [1, 6, 0, 5, 2]
    assert most_confident_errors(y, p, 2, threshold=0.99) == [1, 6]


def test_no_mistakes_gives_an_empty_list():
    assert most_confident_errors([1, 0], [0.9, 0.1], 5) == []

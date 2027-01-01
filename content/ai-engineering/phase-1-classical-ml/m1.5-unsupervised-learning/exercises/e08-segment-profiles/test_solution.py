import numpy as np
import pytest
from solution import profile, distinctive, describe

COLS = ["age", "visits", "basket"]
X = np.array([
    [20, 12, 3000], [22, 10, 3200], [24, 11, 2800],     # segment 0: young, frequent
    [50, 2, 9000], [54, 3, 11000],                        # segment 1: older, rare, big baskets
    [36, 6, 5000], [38, 6, 5200], [40, 6, 5100],          # segment 2: the middle
], float)
labels = np.array([0, 0, 0, 1, 1, 2, 2, 2])


def test_profile_sizes_shares_and_means_in_original_units():
    p = profile(X, labels, COLS)
    assert [s["cluster"] for s in p] == [0, 1, 2]
    assert [s["size"] for s in p] == [3, 2, 3]
    assert p[1]["share"] == pytest.approx(0.25)
    assert p[0]["means"] == pytest.approx({"age": 22.0, "visits": 11.0, "basket": 3000.0})
    assert isinstance(p[0]["size"], int)


def test_labels_that_are_not_0_to_k_are_fine():
    p = profile(X, labels * 10 + 5, COLS)
    assert [s["cluster"] for s in p] == [5, 15, 25]


def test_distinctive_uses_the_overall_mean_and_spread():
    d = distinctive(X, labels, COLS, top=3)
    z = lambda j, m: (m - X[:, j].mean()) / X[:, j].std()
    assert [col for col, _ in d[1]] == ["basket", "age", "visits"]
    assert d[1][0][1] == pytest.approx(z(2, 10000.0))
    assert d[1][1][1] == pytest.approx(z(0, 52.0))
    assert d[1][2][1] == pytest.approx(z(1, 2.5)) and d[1][2][1] < 0
    assert len(distinctive(X, labels, COLS, top=2)[0]) == 2


def test_strongest_column_first_and_ties_in_column_order():
    Y = np.array([[0.0, 0.0], [2.0, 2.0]])
    d = distinctive(Y, [0, 1], ["a", "b"], top=2)
    assert d[1] == [("a", pytest.approx(1.0)), ("b", pytest.approx(1.0))]
    assert d[0] == [("a", pytest.approx(-1.0)), ("b", pytest.approx(-1.0))]


def test_a_column_with_no_spread_says_nothing():
    Y = np.column_stack([X[:, 0], np.full(8, 7.0)])
    d = distinctive(Y, labels, ["age", "region_code"], top=2)
    assert all(col != "region_code" for items in d.values() for col, _ in items)


def test_describe_writes_one_plain_sentence_per_segment():
    lines = describe(X, labels, COLS, top=1)
    assert len(lines) == 3
    assert lines[0].startswith("Segment 0 (38% of customers): ")
    assert lines[1].startswith("Segment 1 (25% of customers): ")
    assert lines[1] == "Segment 1 (25% of customers): basket high (+1.6 sd)"
    assert lines[0] == "Segment 0 (38% of customers): visits high (+1.2 sd)"
    assert describe(X, labels, COLS)[0] == "Segment 0 (38% of customers): visits high (+1.2 sd), age low (-1.1 sd)"

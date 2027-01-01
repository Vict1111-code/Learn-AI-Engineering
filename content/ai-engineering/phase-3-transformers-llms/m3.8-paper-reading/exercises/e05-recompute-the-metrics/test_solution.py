import pytest
from solution import f1_from, metrics, micro_and_macro_f1, mismatches

# Invented counts of a fake-news classifier on 1,000 test posts.
COUNTS = dict(tp=180, fp=45, fn=60, tn=715)


def test_metrics_by_hand():
    m = metrics(**COUNTS)
    assert m["accuracy"] == pytest.approx(0.895)
    assert m["precision"] == pytest.approx(0.8) and m["recall"] == pytest.approx(0.75)
    assert m["f1"] == pytest.approx(2 * 0.8 * 0.75 / 1.55)


def test_empty_denominators_and_bad_counts():
    assert metrics(0, 0, 5, 5)["precision"] == 0.0 and metrics(0, 0, 5, 5)["f1"] == 0.0
    for counts in [(0, 0, 0, 0), (1, -1, 0, 0)]:
        with pytest.raises(ValueError):
            metrics(*counts)


def test_f1_from():
    assert f1_from(0.5, 1.0) == pytest.approx(2 / 3) and f1_from(0.0, 0.0) == 0.0


def test_a_table_that_agrees():
    assert mismatches({"accuracy": 89.5, "precision": 80.0, "recall": 75.0, "f1": 77.4}, **COUNTS) == []
    assert mismatches({"f1": 77.42}, **COUNTS, decimals=2) == []


def test_a_table_that_does_not():
    printed = {"accuracy": 89.5, "precision": 82.0, "recall": 75.0, "f1": 78.3}
    assert mismatches(printed, **COUNTS) == ["f1", "precision"]


def test_rounding_at_the_edge():
    assert mismatches({"accuracy": 89.45}, **COUNTS, decimals=2) == ["accuracy"]
    assert mismatches({"accuracy": 90.0}, **COUNTS, decimals=0) == []


def test_micro_and_macro():
    classes = [(90, 10, 10), (5, 5, 15)]          # a big class done well, a small one done badly
    micro, macro = micro_and_macro_f1(classes)
    assert micro == pytest.approx(f1_from(95 / 110, 95 / 120))
    assert macro == pytest.approx((0.9 + f1_from(0.5, 0.25)) / 2)
    assert macro < micro, "macro F1 lets the small class count as much as the big one"

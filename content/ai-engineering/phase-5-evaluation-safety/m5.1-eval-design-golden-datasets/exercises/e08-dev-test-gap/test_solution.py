import pytest
from solution import binary_metrics, confusion, gap_report

DEV_TRUE = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
DEV_PRED = [1, 1, 1, 1, 0, 0, 0, 0, 0, 1]
TEST_TRUE = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
TEST_PRED = [1, 1, 0, 0, 0, 0, 0, 0, 1, 0]


def test_confusion():
    assert confusion(TEST_TRUE, TEST_PRED) == {"tp": 2, "fp": 1, "fn": 2, "tn": 5}
    with pytest.raises(ValueError):
        confusion([1, 0], [1])
    with pytest.raises(ValueError):
        confusion([], [])


def test_binary_metrics():
    assert binary_metrics(TEST_TRUE, TEST_PRED) == {"accuracy": 0.7, "precision": 0.6667, "recall": 0.5, "f1": 0.5714}


def test_never_escalating_looks_accurate_but_is_useless():
    truth = [1] + [0] * 49
    m = binary_metrics(truth, [0] * 50)
    assert m["accuracy"] == 0.98
    assert m["precision"] == 0.0 and m["recall"] == 0.0 and m["f1"] == 0.0


def test_gap_report_flags_overfitting_to_dev():
    r = gap_report((DEV_TRUE, DEV_PRED), (TEST_TRUE, TEST_PRED))
    assert r["recall"] == {"dev": 1.0, "test": 0.5, "gap": 0.5, "suspicious": True}
    assert r["accuracy"]["gap"] == 0.2
    assert set(r) == {"accuracy", "precision", "recall", "f1"}


def test_gap_report_threshold():
    same = (TEST_TRUE, TEST_PRED)
    r = gap_report(same, same)
    assert all(v["gap"] == 0.0 and not v["suspicious"] for v in r.values())
    r = gap_report((DEV_TRUE, DEV_PRED), (TEST_TRUE, TEST_PRED), max_gap=0.6)
    assert not any(v["suspicious"] for v in r.values())

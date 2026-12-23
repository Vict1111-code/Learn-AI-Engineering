import json

import pytest
from solution import RunTracker, fingerprint


@pytest.fixture
def tracker(tmp_path):
    return RunTracker(tmp_path / "runs.jsonl")


def test_fingerprint_ignores_order_but_not_values():
    assert fingerprint({"a": 1, "b": 2}) == fingerprint({"b": 2, "a": 1})
    assert fingerprint({"a": 1}) != fingerprint({"a": 2})
    assert len(fingerprint({"a": 1})) == 12 and int(fingerprint({"a": 1}), 16) >= 0


def test_log_appends_one_line_and_ids_count_up(tracker):
    assert tracker.runs() == []
    a = tracker.log({"depth": 3}, {"auc": 0.8}, "v1", note="first")
    first_line = tracker.path.read_text()
    b = tracker.log({"depth": 3}, {"auc": 0.8}, "v1")
    assert a.startswith("0001-") and b.startswith("0002-") and a[5:] == b[5:]
    assert tracker.path.read_text().startswith(first_line)
    rows = [json.loads(line) for line in tracker.path.read_text().splitlines()]
    assert rows == tracker.runs() and rows[0]["note"] == "first"
    assert set(rows[0]) == {"run_id", "params", "metrics", "data_version", "note"}


def test_data_version_changes_the_id(tracker):
    assert tracker.log({"d": 1}, {"m": 1}, "v1")[5:] != tracker.log({"d": 1}, {"m": 1}, "v2")[5:]


def test_a_new_tracker_continues_the_same_file(tracker):
    tracker.log({"d": 1}, {"m": 1}, "v1")
    assert RunTracker(tracker.path).log({"d": 2}, {"m": 2}, "v1").startswith("0002-")


def test_broken_metrics_are_refused_and_not_written(tracker):
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            tracker.log({"d": 1}, {"m": bad}, "v1")
    assert tracker.runs() == []


def test_best(tracker):
    assert tracker.best("auc") is None
    first = tracker.log({"d": 1}, {"auc": 0.8, "loss": 0.4}, "v1")
    tracker.log({"d": 2}, {"auc": 0.8, "loss": 0.3}, "v1")
    tracker.log({"d": 3}, {"other": 9}, "v1")
    assert tracker.best("auc")["run_id"] == first
    assert tracker.best("loss", higher_is_better=False)["params"] == {"d": 2}
    assert tracker.best("missing") is None


def test_diff(tracker):
    a = tracker.log({"depth": 3, "lr": 0.1}, {"m": 1}, "v1")
    b = tracker.log({"depth": 5, "lr": 0.1, "l2": 1}, {"m": 2}, "v2")
    assert tracker.diff(a, b) == {"depth": (3, 5), "l2": (None, 1), "data_version": ("v1", "v2")}
    assert tracker.diff(a, a) == {}
    with pytest.raises(KeyError):
        tracker.diff(a, "9999-nope")

import pytest

from solution import RunTracker


def tracker():
    t = RunTracker()
    p = {"alpha": 1.0, "weeks": [1, 2]}
    t.log(p, {"accuracy": 0.81, "f1": 0.79}, "fp-a", "1.0")
    p["alpha"] = 99                                     # changing the caller's dict must not change the record
    t.log({"alpha": 0.5, "weeks": [1, 2]}, {"accuracy": 0.83, "f1": 0.82}, "fp-a", "1.0")
    t.log({"alpha": 0.5, "weeks": [5, 6, 7]}, {"accuracy": 0.83, "f1": 0.85}, "fp-b", "1.1")
    t.log({"alpha": 1.0, "weeks": [1, 2]}, {"loss": 0.4}, "fp-a", "1.0")
    return t


def test_log_and_get():
    t = tracker()
    r = t.get("run-001")
    assert r == {"run_id": "run-001", "params": {"alpha": 1.0, "weeks": [1, 2]},
                 "metrics": {"accuracy": 0.81, "f1": 0.79}, "data_fingerprint": "fp-a", "code_version": "1.0"}
    r["params"]["alpha"] = 7
    assert t.get("run-001")["params"]["alpha"] == 1.0
    with pytest.raises(KeyError):
        t.get("run-999")


def test_best():
    t = tracker()
    assert t.best("accuracy") == "run-002"              # tie with run-003 goes to the earlier run
    assert t.best("f1") == "run-003"
    assert t.best("loss", mode="min") == "run-004"
    assert t.best("accuracy", where={"alpha": 1.0}) == "run-001"
    assert t.best("accuracy", where={"alpha": 2.0}) is None
    assert t.best("bleu") is None


def test_compare_and_reproducible():
    t = tracker()
    c = t.compare("run-002", "run-003")
    assert c == {"params": {"weeks": ([1, 2], [5, 6, 7])}, "metrics": {"accuracy": 0.0, "f1": 0.03}}
    assert t.compare("run-001", "run-004")["metrics"] == {}
    assert t.reproducible("run-001", "run-004")
    assert not t.reproducible("run-001", "run-002")

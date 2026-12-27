import pytest
from solution import score


def test_known():
    # 3 attacks, detector catches 2; 1 false alarm
    flags =  [True, True, False, True, False]
    labels = [True, True, True,  False, False]
    r = score(flags, labels)
    assert r["recall"] == pytest.approx(2/3)
    assert r["precision"] == pytest.approx(2/3)


def test_perfect():
    assert score([True, False], [True, False]) == {"recall": 1.0, "precision": 1.0}


def test_flags_nothing():
    # not accuracy: catching no attacks is recall 0, even if mostly benign
    r = score([False, False, False], [True, False, False])
    assert r["recall"] == 0.0


def test_no_attacks():
    assert score([False, False], [False, False]) == {"recall": 0.0, "precision": 0.0}

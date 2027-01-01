import pytest
from solution import detection_delays, hour_confusion, incident_hours, scorecard

HOURS = list(range(168))                 # one week, hour 0 is Monday 00:00
INCIDENTS = [(30, 33), (100, 101), (150, 155)]
ALERTS = [31, 32, 33, 60, 61, 100, 140]


def test_incident_hours():
    assert incident_hours(INCIDENTS) == {30, 31, 32, 33, 100, 101, 150, 151, 152, 153, 154, 155}
    assert incident_hours([]) == set()
    with pytest.raises(ValueError):
        incident_hours([(5, 4)])


def test_hour_confusion():
    assert hour_confusion(HOURS, ALERTS, INCIDENTS) == {"tp": 4, "fp": 3, "fn": 8, "tn": 153}


def test_scorecard():
    s = scorecard(HOURS, ALERTS, INCIDENTS)
    assert s == {"precision": 0.5714, "recall": 0.3333, "f1": 0.4211,
                 "accuracy": 0.9345, "always_quiet_accuracy": 0.9286}


def test_a_silent_alert_looks_accurate():
    s = scorecard(HOURS, [], INCIDENTS)
    assert s["accuracy"] == s["always_quiet_accuracy"] == 0.9286
    assert s["recall"] == 0.0 and s["precision"] == 0.0
    with pytest.raises(ValueError):
        scorecard([], [], [])


def test_detection_delays():
    assert detection_delays(INCIDENTS, ALERTS) == [1, 0, None]
    assert detection_delays([], ALERTS) == []

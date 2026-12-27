import math

from solution import alert_hours, baseline, hourly, incidents, threshold_for


def ev(hour, bad_n, total, key="order_lookup"):
    return [{"hour": hour, "key": key, "bad": i < bad_n} for i in range(total)]


EVENTS = (ev("2027-01-07T22:00", 0, 9) + ev("2027-01-07T23:00", 1, 8) + ev("2027-01-08T00:00", 0, 10)
          + ev("2027-01-08T01:00", 1, 2) + ev("2027-01-08T02:00", 0, 8) + ev("2027-01-08T03:00", 3, 10)
          + ev("2027-01-08T04:00", 4, 9) + ev("2027-01-08T05:00", 2, 8) + ev("2027-01-08T06:00", 0, 9)
          + ev("2027-01-08T07:00", 3, 8) + ev("2027-01-08T00:00", 5, 5, key="create_refund"))


def test_hourly():
    h = hourly(EVENTS)
    assert h["order_lookup"]["2027-01-08T03:00"] == [3, 10]
    assert h["create_refund"] == {"2027-01-08T00:00": [5, 5]}


def test_baseline():
    counts = hourly(EVENTS)["order_lookup"]
    assert math.isclose(baseline(counts, ["2027-01-07T22:00", "2027-01-07T23:00", "2027-01-08T00:00"]), 1 / 27)
    assert baseline(counts, ["2027-01-09T00:00"]) == 0.0


def test_alert_hours():
    counts = hourly(EVENTS)["order_lookup"]
    # 01:00 has 1 of 2 bad but too few calls; 23:00 is 1 of 8 = 0.125, not above 0.2
    assert alert_hours(counts, 0.2, 5) == ["2027-01-08T03:00", "2027-01-08T04:00", "2027-01-08T05:00", "2027-01-08T07:00"]


def test_incidents():
    counts = hourly(EVENTS)["order_lookup"]
    assert incidents(counts, 0.2, 5) == ["2027-01-08T03:00"]
    assert incidents(counts, 0.2, 5, run=1) == ["2027-01-08T03:00", "2027-01-08T07:00"]
    assert incidents(counts, 0.2, 5, run=4) == []


def test_threshold_for():
    assert threshold_for(0.01, 5, 0.2) == 0.2
    assert math.isclose(threshold_for(0.08, 5, 0.2), 0.4)

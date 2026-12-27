from solution import allowed_bad, budget_left, burn_rate, downtime_minutes, hours_to_empty, sli


def test_sli_and_budget():
    assert sli(995, 1000) == 0.995
    assert sli(0, 0) == 1.0
    assert allowed_bad(0.995, 1_000_000) == 5000
    assert budget_left(0.995, 998_000, 1_000_000) == 0.6
    assert budget_left(0.995, 990_000, 1_000_000) == -1.0
    assert budget_left(0.995, 0, 0) == 1.0


def test_burn_rate():
    assert burn_rate(0.995, 995, 1000) == 1.0
    assert burn_rate(0.995, 900, 1000) == 20.0
    assert burn_rate(0.999, 999, 1000) == 1.0
    assert burn_rate(0.995, 0, 0) == 0.0


def test_time_and_downtime():
    assert hours_to_empty(0.995, 1.0) == 720.0
    assert hours_to_empty(0.995, 14.4) == 50.0
    assert hours_to_empty(0.995, 2.0, spent=0.5) == 180.0
    assert hours_to_empty(0.995, 0) is None
    assert downtime_minutes(0.995) == 216.0
    assert downtime_minutes(0.999) == 43.2
    assert downtime_minutes(0.9999, period_days=30) == 4.3

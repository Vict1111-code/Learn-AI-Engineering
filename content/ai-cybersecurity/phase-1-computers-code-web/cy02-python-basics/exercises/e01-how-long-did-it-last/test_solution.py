from solution import duration


def test_seconds_only():
    assert duration(45) == "45 s"
    assert duration(0) == "0 s"
    assert duration(59) == "59 s"


def test_minutes_and_seconds():
    assert duration(138) == "2 min 18 s"
    assert duration(60) == "1 min 0 s"
    assert duration(3599) == "59 min 59 s"


def test_hours():
    assert duration(4215) == "1 h 10 min 15 s"
    assert duration(3600) == "1 h 0 min 0 s"
    assert duration(90000) == "25 h 0 min 0 s"

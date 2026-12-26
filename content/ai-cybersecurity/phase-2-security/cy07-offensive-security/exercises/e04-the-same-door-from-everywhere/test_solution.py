from solution import impossible_travel


def test_fast_jump_is_flagged():
    events = [("ada", 0, "NG"), ("ada", 20, "US")]
    assert impossible_travel(events) == ["ada"]


def test_slow_trip_is_not_flagged():
    # same two places, but a week apart: an ordinary trip
    events = [("bola", 0, "NG"), ("bola", 10000, "US")]
    assert impossible_travel(events) == []


def test_same_place_is_fine():
    events = [("chidi", 0, "NG"), ("chidi", 5, "NG"), ("chidi", 10, "NG")]
    assert impossible_travel(events) == []


def test_order_does_not_matter():
    events = [("deng", 30, "US"), ("deng", 0, "NG")]
    assert impossible_travel(events) == ["deng"]


def test_window():
    events = [("eze", 0, "NG"), ("eze", 90, "US")]
    assert impossible_travel(events, window=60) == []
    assert impossible_travel(events, window=120) == ["eze"]

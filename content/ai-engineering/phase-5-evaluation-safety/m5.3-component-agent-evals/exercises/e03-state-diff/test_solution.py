from solution import clashes, diff, expected_change_made, touched, unexpected

BEFORE = {
    "e1": {"title": "Design review", "day": "Mon", "start": "15:00", "status": "booked"},
    "e2": {"title": "1:1 with Sade", "day": "Mon", "start": "17:00", "status": "booked"},
    "e3": {"title": "Gym", "day": "Tue", "start": "07:00", "status": "booked"},
}
AFTER = {
    "e1": {"title": "Design review", "day": "Mon", "start": "16:00", "status": "booked"},
    "e3": {"title": "Gym", "day": "Tue", "start": "07:00", "status": "booked", "note": "moved by agent"},
    "e4": {"title": "Design review (copy)", "day": "Mon", "start": "16:00", "status": "booked"},
}


def test_diff():
    assert diff(BEFORE, AFTER) == [
        ("changed", "e1", "start", "15:00", "16:00"),
        ("removed", "e2"),
        ("changed", "e3", "note", None, "moved by agent"),
        ("added", "e4"),
    ]
    assert diff(BEFORE, BEFORE) == []


def test_touched_and_unexpected():
    changes = diff(BEFORE, AFTER)
    assert touched(changes) == {"e1", "e2", "e3", "e4"}
    assert unexpected(changes, {"e1"}) == changes[1:]
    assert unexpected(changes, {"e1", "e2", "e3", "e4"}) == []


def test_expected_change():
    changes = diff(BEFORE, AFTER)
    assert expected_change_made(changes, "e1", "start", "16:00")
    assert not expected_change_made(changes, "e1", "start", "15:30")
    assert not expected_change_made(changes, "e2", "start", "16:00")


def test_clashes():
    assert clashes(AFTER) == [("Mon", "16:00")]
    cancelled = dict(AFTER, e4=dict(AFTER["e4"], status="cancelled"))
    assert clashes(cancelled) == []

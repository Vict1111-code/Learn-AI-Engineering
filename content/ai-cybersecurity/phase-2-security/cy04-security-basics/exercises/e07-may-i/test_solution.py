from datetime import datetime

import pytest
from solution import why_not

NIGHT = datetime(2027, 1, 5, 23, 40)


def permission(**change):
    return {"networks": ["192.168.1.0/28", "127.0.0.1"], "excluded": ["192.168.1.10", "192.168.1.12/30"], "first_day": "2027-01-04",
            "last_day": "2027-01-08", "hours": [20, 6], "actions": ["scan"], **change}


def ask(address="192.168.1.5", when=NIGHT, action="scan", **change):
    return why_not(permission(**change), address, when, action)


def test_allowed():
    assert ask() is None and ask("127.0.0.1") is None and ask("192.168.1.0") is None


@pytest.mark.parametrize("address", ["192.168.1.10", "192.168.1.12", "192.168.1.13", "192.168.1.15"])
def test_exclusions_always_win(address):
    assert ask(address) == "excluded"


@pytest.mark.parametrize("address", ["192.168.1.16", "192.168.1.20", "192.168.2.5", "127.0.0.2", "8.8.8.8", "::1"])
def test_outside(address):
    assert ask(address) == "not in the permission"


@pytest.mark.parametrize("address", ["", "192.168.1", "192.168.1.256", "clinic.example", "192.168.1.5/28", "192.168.1.5; rm", " 192.168.1.5"])
def test_nonsense(address):
    assert ask(address) == "not an address"


@pytest.mark.parametrize("day,hour,reason", [
    (3, 23, "wrong day"), (4, 0, None), (4, 20, None), (8, 23, None), (9, 0, "wrong day"),
    (5, 19, "wrong hour"), (5, 20, None), (5, 5, None), (5, 6, "wrong hour"), (5, 12, "wrong hour"),
])
def test_days_and_a_night_over_midnight(day, hour, reason):
    assert ask(when=datetime(2027, 1, day, hour, 59)) == reason


@pytest.mark.parametrize("hour,reason", [(8, "wrong hour"), (9, None), (16, None), (17, "wrong hour"), (23, "wrong hour")])
def test_office_hours(hour, reason):
    assert ask(when=datetime(2027, 1, 5, hour, 30), hours=[9, 17]) == reason


def test_equal_hours_are_the_whole_day():
    assert all(ask(when=datetime(2027, 1, 5, h), hours=[0, 0]) is None for h in range(24))


def test_actions():
    assert ask(action="guess passwords") == "wrong action" and ask(actions=[]) == "wrong action" and ask(action="Scan") == "wrong action"


def test_the_first_reason_counts():
    late = datetime(2028, 1, 1, 12)
    assert ask("x", late, "attack") == "not an address"
    assert ask("192.168.1.10", late, "attack") == "excluded"
    assert ask("8.8.8.8", late, "attack") == "not in the permission"
    assert ask(when=late, action="attack") == "wrong day"
    assert ask(when=NIGHT.replace(hour=12), action="attack") == "wrong hour"


def test_a_network_with_a_host_number():
    assert ask("192.168.1.3", networks=["192.168.1.10/28"]) is None


@pytest.mark.parametrize("key", ["networks", "excluded", "first_day", "last_day", "hours", "actions"])
def test_a_permission_with_a_gap(key):
    p = permission()
    del p[key]
    with pytest.raises(ValueError, match=key):
        why_not(p, "192.168.1.5", NIGHT, "scan")

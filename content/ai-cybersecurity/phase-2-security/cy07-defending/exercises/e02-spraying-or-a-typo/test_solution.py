from datetime import datetime, timedelta, timezone

from solution import find_spraying

START = datetime(2027, 2, 12, 22, 0, tzinfo=timezone.utc)


def e(minutes, user, ip, ok=False):
    return {"time": (START + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ"), "host": "jump-01", "user": user,
            "ip": ip, "ok": ok, "method": "password", "invalid": False}


SPRAY = [e(20 + 2 * k, u, "198.51.100.48") for k, u in enumerate(["bayo", "segun", "admin", "test", "amaka", "emeka", "ngozi"])]
SCANNER = [e(k / 30, "root", "192.0.2.9") for k in range(60)]
TYPO = [e(70, "amaka", "10.20.0.23"), e(70.1, "amaka", "10.20.0.23"), e(70.2, "amaka", "10.20.0.23"), e(71, "amaka", "10.20.0.23", ok=True)]


def test_the_spray_is_found():
    assert find_spraying(SPRAY) == [{"ip": "198.51.100.48", "users": 7, "succeeded": []}]


def test_the_account_that_fell():
    events = SPRAY + [e(40, "tunde", "198.51.100.48", ok=True), e(41, "tunde", "198.51.100.48", ok=True)]
    assert find_spraying(events)[0]["succeeded"] == ["tunde"]


def test_noise_is_not_spraying():
    assert find_spraying(SCANNER + TYPO) == []


def test_everything_together_in_any_order():
    events = SCANNER + TYPO + SPRAY + [e(40, "tunde", "198.51.100.48", ok=True)]
    events.reverse()
    assert find_spraying(events) == [{"ip": "198.51.100.48", "users": 7, "succeeded": ["tunde"]}]


def test_a_login_from_another_address_does_not_count():
    events = SPRAY + [e(40, "tunde", "10.20.0.11", ok=True)]
    assert find_spraying(events)[0]["succeeded"] == []


def test_a_login_before_the_spray_does_not_count():
    events = SPRAY + [e(1, "kemi", "198.51.100.48", ok=True)]
    assert find_spraying(events)[0]["succeeded"] == []


def test_the_window_slides():
    names = ["a", "b", "c", "d", "e"]
    events = [e(20 + 6 * k, u, "203.0.113.5") for k, u in enumerate(names)]      # 22:20 to 22:44, across the half hour
    assert [x["ip"] for x in find_spraying(events)] == ["203.0.113.5"]


def test_too_slow_for_the_window():
    events = [e(20 * k, f"user{k}", "203.0.113.5") for k in range(8)]           # one name every 20 minutes
    assert find_spraying(events) == []
    assert [x["ip"] for x in find_spraying(events, window=6000)] == ["203.0.113.5"]


def test_four_names_are_not_enough():
    events = [e(k, u, "203.0.113.5") for k, u in enumerate(["a", "b", "c", "d"] * 5)]
    assert find_spraying(events) == []
    assert find_spraying(events, min_users=4)[0]["users"] == 4


def test_sorted_by_address():
    other = [e(20 + k, f"n{k}", "203.0.113.77") for k in range(6)]
    assert [x["ip"] for x in find_spraying(SPRAY + other)] == ["198.51.100.48", "203.0.113.77"]

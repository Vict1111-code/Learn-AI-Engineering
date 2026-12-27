from solution import alerts, burn, fires


def week(bad_by_minute, length=600):
    return [{"good": 100 - bad_by_minute.get(m, 0), "total": 100} for m in range(length)]


def test_burn():
    s = week({0: 50, 1: 50})
    assert burn(s, 1, 2, 0.995) == 100.0
    assert burn(s, 9, 10, 0.995) == 20.0
    assert burn(s, 59, 60, 0.995) == 3.33
    assert burn([], 0, 5, 0.995) == 0.0
    assert burn([{"good": 0, "total": 0}], 0, 5, 0.995) == 0.0


def test_one_bad_minute_does_not_page():
    s = week({100: 30})
    assert fires(s, 100) is None
    assert alerts(s) == []


def test_outage_pages_then_stops():
    s = week({m: 100 for m in range(200, 220)})
    assert fires(s, 203) != "page"               # 4 bad minutes: one-hour burn 13.3
    assert fires(s, 204) == "page"
    pages = [a for a in alerts(s) if a["severity"] == "page"]
    assert pages[0]["start"] == 204
    assert pages[-1]["end"] == 248                 # minute 249 is the first whose 30-minute window is clean


def test_slow_burn_is_a_ticket():
    s = week({m: 2 for m in range(600)})            # 2% for ten hours: burn 4
    assert fires(s, 599) == "ticket"
    assert {a["severity"] for a in alerts(s)} == {"ticket"}

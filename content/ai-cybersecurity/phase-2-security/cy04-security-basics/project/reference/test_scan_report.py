from datetime import datetime, timezone

import pytest
from scan_report import build, clean, compare, read_scan, why_not

PERMISSION = {"networks": ["192.168.1.0/28"], "excluded": ["192.168.1.10"], "first_day": "2027-01-04", "last_day": "2027-01-08", "hours": [20, 6], "actions": ["scan"]}
NIGHT = datetime(2027, 1, 5, 23, tzinfo=timezone.utc)
A = "192.168.1.2"


def test_allowed():
    assert why_not(PERMISSION, A, NIGHT, "scan") is None


def test_the_excluded_monitor():
    assert why_not(PERMISSION, "192.168.1.10", NIGHT, "scan") == "excluded"


def test_over_midnight():
    assert why_not(PERMISSION, A, NIGHT.replace(hour=5), "scan") is None
    assert why_not(PERMISSION, A, NIGHT.replace(hour=6), "scan") == "wrong hour"


def test_a_gap_is_an_error():
    with pytest.raises(ValueError):
        why_not({}, A, NIGHT, "scan")


def test_no_new_lines_from_outside():
    assert clean("a\nb\x1b[2J") == "a b [2J"


def test_compare():
    assert compare({(A, "80/tcp"): "x"}, {(A, "443/tcp"): "y"}) == [("gone", A, "80/tcp", "x"), ("new", A, "443/tcp", "y")]


def test_ports_without_permission_do_not_appear():
    after = (NIGHT, [A, "8.8.8.8"], {("8.8.8.8", "4711/tcp"): "heart"})
    text, clean_test = build(PERMISSION, (NIGHT, [A], {}), after)
    assert "4711" not in text and "8.8.8.8" in text and "Open ports now: 0" in text and not clean_test


def test_nothing_changed():
    s = (NIGHT, [A], {(A, "80/tcp"): "x"})
    assert "Nothing changed." in build(PERMISSION, s, s)[0]


def test_a_web_page_is_not_a_scan():
    with pytest.raises(ValueError):
        read_scan("<html></html>")

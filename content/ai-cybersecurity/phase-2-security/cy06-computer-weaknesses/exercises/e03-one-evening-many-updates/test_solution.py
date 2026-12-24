import copy
from datetime import date

import pytest
from solution import todo

TODAY = date(2027, 1, 19)


def older(a, b):
    """Enough for these tests: numbers with dots."""
    return [int(x) for x in a.split(".")] < [int(x) for x in b.split(".")]


def adv(number, package, fixed, published="2027-01-11", cvss=5.0, epss=0.001, used=False):
    return {"id": f"HC-{number}", "package": package, "fixed": fixed, "published": published, "cvss": cvss, "epss": epss, "known_exploited": used}


def due(**more):
    return todo({"p": "1.0"}, [adv(1, "p", "1.1", **more)], TODAY, older)[0]["due"]


@pytest.mark.parametrize("more, expected", [
    ({"used": True, "cvss": 3.0}, "2027-01-13"),
    ({"cvss": 7.0, "epss": 0.1}, "2027-01-18"),
    ({"cvss": 9.8, "epss": 0.099}, "2027-02-10"),
    ({"cvss": 6.9, "epss": 0.9}, "2027-04-11"),
    ({"published": "2026-12-31", "used": True}, "2027-01-02"),
])
def test_the_days(more, expected):
    assert due(**more) == expected


def test_only_what_we_have_and_what_is_old():
    packages = {"nginx": "1.24.9", "curl": "8.5.0"}
    advisories = [adv(1, "nginx", "1.24.58"), adv(2, "curl", "8.5.0"), adv(3, "curl", "8.4.9"), adv(4, "vlc", "3.0", used=True)]
    assert [e["package"] for e in todo(packages, advisories, TODAY, older)] == ["nginx"]


def test_the_whole_entry():
    assert todo({"nginx": "1.24.0"}, [adv(4, "nginx", "1.24.6", cvss=7.5, epss=0.61, used=True)], TODAY, older) == [
        {"package": "nginx", "installed": "1.24.0", "needs": "1.24.6", "ids": ["HC-4"], "due": "2027-01-13", "late": True}]


def test_one_line_for_each_package():
    advisories = [adv(9, "p", "1.10", cvss=5), adv(2, "p", "1.9", used=True), adv(5, "p", "1.2", cvss=8), adv(1, "p", "0.9", used=True, published="2020-01-01")]
    for order in (advisories, advisories[::-1]):
        (entry,) = todo({"p": "1.0"}, order, TODAY, older)
        assert entry["needs"] == "1.10", "the newest, compared as versions"
        assert entry["ids"] == ["HC-2", "HC-5", "HC-9"], "only the open ones, sorted"
        assert entry["due"] == "2027-01-13", "the earliest date"


def test_late_begins_on_the_day_after():
    a = [adv(1, "p", "1.1", used=True)]                                         # due on 13 January
    assert [todo({"p": "1.0"}, a, date(2027, 1, d), older)[0]["late"] for d in (12, 13, 14)] == [False, False, True]


def test_the_order():
    packages = {"d": "1", "c": "1", "b": "1", "a": "1"}
    advisories = [adv(1, "d", "2", cvss=9.9), adv(2, "c", "2", used=True), adv(3, "b", "2", used=True), adv(4, "a", "2", cvss=1)]
    assert [e["package"] for e in todo(packages, advisories, TODAY, older)] == ["b", "c", "d", "a"]


def test_nothing_to_do():
    assert todo({}, [adv(1, "p", "2")], TODAY, older) == [] == todo({"p": "3"}, [adv(1, "p", "2")], TODAY, older) == todo({"p": "3"}, [], TODAY, older)


def test_the_data_is_not_changed():
    packages, advisories = {"p": "1.0"}, [adv(1, "p", "1.1"), adv(2, "p", "1.2")]
    before = copy.deepcopy((packages, advisories))
    todo(packages, advisories, TODAY, older)
    assert (packages, advisories) == before

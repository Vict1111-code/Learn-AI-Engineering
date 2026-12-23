from datetime import datetime

import pytest
from solution import check

NOW = datetime(2027, 1, 19, 1, 0)
TEST = {"on": "2027-01-10T10:00", "sha256": "aa"}


def copy(of="bookings", place="clinic", medium="disk", connected=True, made="2027-01-18T02:00", sha256="aa", restored=None):
    return {"of": of, "place": place, "medium": medium, "connected": connected, "made": made, "sha256": sha256, "restored": restored}


A = copy(restored=TEST)
B = copy(place="Mrs. Bello's home", medium="usb", connected=False)
NEEDS = {"bookings": 24}


def problems(*copies, needs=NEEDS):
    return [p for _, p in check(needs, list(copies), NOW)]


def test_all_is_well():
    assert check(NEEDS, [A, B], NOW) == []


def test_no_copy_at_all():
    assert check({"b": 1, "a": 1}, [], NOW) == [("a", "no good copy"), ("b", "no good copy")]


def test_a_single_copy_on_the_same_disk():
    assert problems(copy()) == ["always connected", "fewer than 3", "never tested", "nothing outside", "one kind of medium"]


@pytest.mark.parametrize("made, good", [("2027-01-18T01:00", True), ("2027-01-18T00:59", False), ("2027-01-19T01:00", True), ("2027-01-19T01:01", False), ("2026-01-18T02:00", False)])
def test_the_age(made, good):
    assert (problems(copy(made=made)) == ["no good copy"]) is not good


def test_only_good_copies_count():
    old = {**B, "made": "2027-01-01T02:00"}
    assert problems(A, old) == ["always connected", "fewer than 3", "nothing outside", "one kind of medium"]


@pytest.mark.parametrize("b, expected", [
    ({"medium": "disk"}, ["one kind of medium"]), ({"place": "clinic"}, ["nothing outside"]), ({"connected": True}, ["always connected"]),
])
def test_one_thing_is_missing(b, expected):
    assert problems(A, {**B, **b}) == expected


@pytest.mark.parametrize("restored, tested", [
    ({"on": "2026-10-21T01:00", "sha256": "aa"}, True), ({"on": "2026-10-21T00:59", "sha256": "aa"}, False),
    ({"on": "2027-01-10T10:00", "sha256": "ab"}, False), ({"on": "2027-02-10T10:00", "sha256": "aa"}, False), (None, False),
])
def test_the_restore_test(restored, tested):
    assert problems({**A, "restored": restored}, B) == ([] if tested else ["never tested"])


def test_the_test_of_an_older_copy_counts():
    assert problems({**A, "restored": None}, B, copy(made="2027-01-09T02:00", sha256="cc", restored={"on": "2027-01-10T10:00", "sha256": "cc"})) == []


def test_each_kind_of_data_for_itself():
    week = [copy(of="photos", made="2027-01-13T02:00"), copy(of="photos", made="2027-01-14T02:00", place="bank", medium="usb", connected=False, restored=TEST)]
    assert check({"photos": 168, "bookings": 24}, [A, B, *week], NOW) == []
    assert check({"photos": 24, "bookings": 24}, [A, B, *week], NOW) == [("photos", "no good copy")]


def test_copies_of_things_that_nobody_needs():
    assert check({}, [A, B], NOW) == []

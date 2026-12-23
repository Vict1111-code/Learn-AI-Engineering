import copy
import itertools

import pytest
from solution import change, may, visible


def user(role="nurse", house="north"):
    return {"name": "x", "role": role, "house": house}


def booking(house="north", state="open", **more):
    return {"id": 1, "house": house, "day": "2027-01-04", "note": "", "nurse": "ngozi", "state": state, **more}


YES = {("nurse", "see"), ("nurse", "change"), ("manager", "see"), ("manager", "change"), ("manager", "delete"), ("accountant", "see")}


@pytest.mark.parametrize("role,action,same,state", itertools.product(["nurse", "manager", "accountant"], ["see", "change", "delete"], [True, False], ["open", "done"]))
def test_the_whole_table(role, action, same, state):
    want = (role, action) in YES and (same or role == "accountant") and (action == "see" or state == "open")
    assert may(user(role), action, booking("north" if same else "south", state)) is want


@pytest.mark.parametrize("u", [None, {}, user("trainee"), user("Manager"), user(None), user(""), {"name": "x", "house": "north"}])
@pytest.mark.parametrize("action", ["see", "change", "delete"])
def test_unknown_people_may_nothing(u, action):
    assert may(u, action, booking()) is False


@pytest.mark.parametrize("action", ["", None, "SEE", "print", "see "])
def test_unknown_actions_are_no(action):
    assert may(user("manager"), action, booking()) is False


def test_missing_things_are_no():
    b, u = booking(), user()
    del b["house"], u["house"]
    assert may(u, "see", b) is False, "two missing houses are not the same house"
    assert may(user("manager", None), "see", booking(None)) is False
    b = booking()
    del b["state"]
    assert may(user("manager"), "delete", b) is False


def test_visible():
    all_of_them = [booking("south", id=1), booking("north", id=2), booking("north", "done", id=3)]
    assert [b["id"] for b in visible(user("nurse"), all_of_them)] == [2, 3]
    assert [b["id"] for b in visible(user("accountant"), all_of_them)] == [1, 2, 3]
    assert visible(user("trainee"), all_of_them) == [] == visible(None, all_of_them)


def test_a_nurse_changes_two_fields():
    assert change(user(), booking(), {"day": "2027-02-01", "note": "new"}) == booking(day="2027-02-01", note="new")
    assert change(user(), booking(), {"note": "new"}) == booking(note="new")


def test_other_fields_are_ignored():
    form = {"note": "new", "nurse": "chuka", "house": "south", "state": "done", "id": 99, "role": "manager"}
    assert change(user(), booking(), form) == booking(note="new")
    assert change(user("manager"), booking(), form) == booking(note="new", nurse="chuka")


def test_the_other_house_does_not_exist():
    for role in ("nurse", "manager", "trainee"):
        with pytest.raises(LookupError):
            change(user(role), booking("south"), {"note": "x"})


def test_visible_but_not_changeable():
    for u, b in ((user("accountant"), booking()), (user("nurse"), booking(state="done")), (user("manager"), booking(state="done"))):
        with pytest.raises(PermissionError):
            change(u, b, {"note": "x"})


def test_nothing_is_changed_in_place():
    b, form = booking(), {"note": "new", "state": "done"}
    before = copy.deepcopy((b, form))
    change(user(), b, form)
    assert (b, form) == before

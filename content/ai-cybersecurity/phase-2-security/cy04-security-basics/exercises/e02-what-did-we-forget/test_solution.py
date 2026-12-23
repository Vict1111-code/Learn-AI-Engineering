import pytest
from solution import lonely, unprotected

ZONES = {"browser": "internet", "phone": "internet", "app": "clinic", "notes.db": "clinic", "USB disk": "drawer", "printer": "clinic"}


def flow(a, b, data="notes", **more):
    return {"from": a, "to": b, "data": data, **more}


def test_only_crossing_and_unprotected():
    flows = [
        flow("browser", "app", "password", protection="scrypt"),
        flow("app", "notes.db", "notes", protection=""),
        flow("notes.db", "USB disk", "everything", protection=""),
        flow("app", "phone", "pages", protection=""),
    ]
    assert unprotected(ZONES, flows) == [("notes.db", "USB disk", "everything"), ("app", "phone", "pages")]


def test_same_zone_is_not_a_boundary():
    assert unprotected(ZONES, [flow("browser", "phone", protection="")]) == []


@pytest.mark.parametrize("more", [{}, {"protection": None}, {"protection": ""}, {"protection": "   "}])
def test_all_kinds_of_nothing(more):
    assert unprotected(ZONES, [flow("browser", "app", **more)]) == [("browser", "app", "notes")]


def test_both_directions_count_separately():
    flows = [flow("browser", "app", "form", protection="checks"), flow("app", "browser", "page")]
    assert unprotected(ZONES, flows) == [("app", "browser", "page")]


def test_lonely():
    assert lonely(ZONES, [flow("browser", "app"), flow("app", "notes.db")]) == ["USB disk", "phone", "printer"]
    assert lonely({"a": "x", "b": "y"}, [flow("a", "b")]) == []
    assert lonely({"b": "y", "a": "x"}, []) == ["a", "b"]


@pytest.mark.parametrize("f", [flow("notes.db", "Uncle Ben's computer"), flow("Uncle Ben's computer", "app", protection="a promise")])
@pytest.mark.parametrize("function", [unprotected, lonely])
def test_unknown_places_are_loud(function, f):
    with pytest.raises(ValueError, match="Uncle Ben"):
        function(ZONES, [f])


def test_no_arrows():
    assert unprotected(ZONES, []) == []

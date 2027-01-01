import pytest
from solution import attribute, blame_share, first_failure, masked


def rec(i, route=True, retrieve=True, generate=True, check=True):
    return {"id": i, "checks": {"route": route, "retrieve": retrieve, "generate": generate, "check": check}}


RECORDS = [
    rec("q1"),
    rec("q2", retrieve=False, generate=False),
    rec("q3", generate=False),
    rec("q4", route=False, retrieve=False, generate=False, check=False),
    rec("q5", retrieve=False),
    rec("q6", check=False),
    rec("q7"),
    rec("q8", retrieve=False, check=False),
]


def test_first_failure():
    assert first_failure(RECORDS[0]) is None
    assert first_failure(RECORDS[1]) == "retrieve"
    assert first_failure(RECORDS[3]) == "route"


def test_first_failure_needs_every_stage():
    with pytest.raises(ValueError):
        first_failure({"id": "x", "checks": {"route": True}})
    assert first_failure({"id": "x", "checks": {"route": True}}, stages=("route",)) is None


def test_attribute():
    assert attribute(RECORDS) == {"route": 1, "retrieve": 3, "generate": 1, "check": 1, "passed": 2}


def test_blame_share():
    assert blame_share(RECORDS) == {"route": 0.1667, "retrieve": 0.5, "generate": 0.1667, "check": 0.1667}
    assert blame_share([rec("ok")]) == {"route": 0.0, "retrieve": 0.0, "generate": 0.0, "check": 0.0}


def test_masked():
    assert masked(RECORDS) == [
        ("q2", "retrieve", ["generate"]),
        ("q4", "route", ["retrieve", "generate", "check"]),
        ("q8", "retrieve", ["check"]),
    ]

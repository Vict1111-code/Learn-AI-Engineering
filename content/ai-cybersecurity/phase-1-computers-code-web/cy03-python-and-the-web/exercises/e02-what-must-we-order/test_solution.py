import json

import pytest
from solution import orders


def ask(*rows):
    return orders(json.dumps(list(rows)))


def row(item="gloves", boxes=2, minimum=10, **more):
    return {"item": item, "boxes": boxes, "minimum": minimum, **more}


def test_normal():
    assert ask(row(), row("masks", 40, 20)) == {"order": [{"item": "gloves", "amount": 8}], "unusable": 0}


def test_edge():
    assert ask(row(boxes=10))["order"] == []
    assert ask(row(boxes=9))["order"] == [{"item": "gloves", "amount": 1}]


def test_only_two_fields_leave():
    assert ask(row(price=1500, shelf="A1", supplier_phone="0803"))["order"] == [{"item": "gloves", "amount": 8}]


def test_order_is_kept():
    assert [x["item"] for x in ask(row("z"), row("a"), row("m"))["order"]] == ["z", "a", "m"]


def test_nothing_is_not_an_error():
    assert orders("[]") == {"order": [], "unusable": 0}


@pytest.mark.parametrize("bad", [
    {"item": "gloves", "minimum": 5}, {"item": "gloves", "boxes": 5}, {"boxes": 1, "minimum": 5},
    row(boxes="2"), row(minimum="10"), row(boxes=None), row(boxes=2.5), row(boxes=-1), row(boxes=True), row(item=7), row(item=None),
    "gloves", 7, None, ["gloves", 2, 10],
])
def test_unusable_rows_are_counted(bad):
    assert ask(bad, row("masks", 0, 1)) == {"order": [{"item": "masks", "amount": 1}], "unusable": 1}


@pytest.mark.parametrize("text", ["<html>Error 500</html>", "", '{"error": "try later"}', '"hello"', "null", "[1, 2"])
def test_a_bad_answer_is_loud(text):
    with pytest.raises(ValueError) as problem:
        orders(text)
    assert "Expecting value" not in str(problem.value), "write a message that a person understands"

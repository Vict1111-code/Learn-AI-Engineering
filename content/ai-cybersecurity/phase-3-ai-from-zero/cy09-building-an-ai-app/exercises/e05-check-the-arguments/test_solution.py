from solution import validate

SCHEMA = {"order_id": {"type": str, "required": True},
          "limit": {"type": int, "required": False}}


def test_valid():
    assert validate({"order_id": "A1", "limit": 5}, SCHEMA) == []


def test_missing_required():
    assert validate({"limit": 5}, SCHEMA) == ["order_id is required"]


def test_wrong_type():
    assert validate({"order_id": 7}, SCHEMA) == ["order_id must be str"]


def test_extra_field_not_allowed():
    assert validate({"order_id": "A1", "evil": "x"}, SCHEMA) == ["evil is not allowed"]


def test_bool_is_not_int():
    # True is a bool; an int field must reject it
    assert validate({"order_id": "A1", "limit": True}, SCHEMA) == ["limit must be int"]

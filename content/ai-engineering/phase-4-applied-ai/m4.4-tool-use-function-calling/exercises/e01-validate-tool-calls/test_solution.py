from solution import error_result, parse_call, validate

ORDER = {"type": "string", "pattern": "^ORD-[0-9]{6}$"}
TOOLS = {
    "get_order_status": {"type": "object", "properties": {"order_id": ORDER}, "required": ["order_id"],
                         "additionalProperties": False},
    "reschedule_delivery": {"type": "object", "properties": {
        "order_id": ORDER, "days_from_now": {"type": "integer", "minimum": 1, "maximum": 7},
        "slot": {"type": "string", "enum": ["morning", "afternoon", "evening"]},
        "note": {"type": "string", "maxLength": 20}},
        "required": ["order_id", "days_from_now", "slot"], "additionalProperties": False},
    "list_orders": {"type": "object", "properties": {
        "order_ids": {"type": "array", "items": ORDER, "maxItems": 3},
        "include_delivered": {"type": "boolean"}, "limit": {"type": "number", "minimum": 1}}},
}


def test_valid_calls():
    assert validate({"order_id": "ORD-554433"}, TOOLS["get_order_status"]) == []
    assert validate({"order_id": "ORD-554433", "days_from_now": 2, "slot": "morning"}, TOOLS["reschedule_delivery"]) == []
    assert validate({"order_ids": ["ORD-000001"], "include_delivered": False, "limit": 2.5}, TOOLS["list_orders"]) == []


def test_missing_and_extra_fields():
    assert validate({}, TOOLS["get_order_status"]) == ["$: missing required field order_id"]
    assert validate({"order_id": "ORD-554433", "note": "x"}, TOOLS["get_order_status"]) == ["$: unexpected field note"]
    assert validate({"anything": 1}, TOOLS["list_orders"]) == []        # extra fields allowed there


def test_formats_ranges_enums_lengths():
    errs = validate({"order_id": "ORD-55443", "days_from_now": 365, "slot": "night", "note": "x" * 25},
                    TOOLS["reschedule_delivery"])
    assert errs == ["$.order_id: does not match ^ORD-[0-9]{6}$", "$.days_from_now: must be <= 7",
                    "$.slot: must be one of morning, afternoon, evening", "$.note: must have at most 20 characters"]
    assert validate({"order_id": "ORD-554433", "days_from_now": 0, "slot": "morning"},
                    TOOLS["reschedule_delivery"]) == ["$.days_from_now: must be >= 1"]


def test_types_and_booleans():
    assert validate({"order_id": "ORD-554433", "days_from_now": "2", "slot": "morning"},
                    TOOLS["reschedule_delivery"]) == ["$.days_from_now: must be integer"]
    assert validate({"order_id": "ORD-554433", "days_from_now": True, "slot": "morning"},
                    TOOLS["reschedule_delivery"]) == ["$.days_from_now: must be integer"]
    assert validate({"limit": False}, TOOLS["list_orders"]) == ["$.limit: must be number"]
    assert validate("x", TOOLS["get_order_status"]) == ["$: must be object"]
    assert validate(3.0, {"type": "integer"}) == ["$: must be integer"]


def test_arrays():
    assert validate({"order_ids": ["ORD-000001", 5]}, TOOLS["list_orders"]) == ["$.order_ids[1]: must be string"]
    assert validate({"order_ids": ["a"] * 4}, TOOLS["list_orders"])[0] == "$.order_ids: must have at most 3 items"


def test_parse_call():
    assert parse_call("get_order_status", '{"order_id": "ORD-554433"}', TOOLS) == ({"order_id": "ORD-554433"}, [])
    assert parse_call("delete_everything", "{}", TOOLS) == (None, ["unknown tool delete_everything"])
    assert parse_call("get_order_status", "{not json", TOOLS) == (None, ["arguments are not a JSON object"])
    assert parse_call("get_order_status", "[1, 2]", TOOLS) == (None, ["arguments are not a JSON object"])
    args, errs = parse_call("get_order_status", '{"order_id": "123"}', TOOLS)
    assert args == {"order_id": "123"} and errs == ["$.order_id: does not match ^ORD-[0-9]{6}$"]


def test_error_result():
    assert error_result(["$.a: must be integer", "$: missing required field b"]) == (
        "Invalid arguments: $.a: must be integer; $: missing required field b Fix the arguments and call the tool again.")

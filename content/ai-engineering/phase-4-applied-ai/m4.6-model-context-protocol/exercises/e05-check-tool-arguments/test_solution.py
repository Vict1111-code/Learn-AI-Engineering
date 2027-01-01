from solution import call_tool, check_arguments

SCHEMA = {
    "type": "object",
    "properties": {
        "subject": {"type": "string", "minLength": 5, "maxLength": 120},
        "priority": {"type": "string", "enum": ["low", "normal", "urgent"]},
        "order_id": {"type": "string", "pattern": "^A-[0-9]{4}$"},
        "items": {"type": "integer", "minimum": 1, "maximum": 20},
        "weight_kg": {"type": "number", "minimum": 0},
        "gift": {"type": "boolean"},
        "tags": {"type": "array"},
    },
    "required": ["subject", "priority"],
    "additionalProperties": False,
}

GOOD = {"subject": "Blender arrived cracked", "priority": "urgent", "order_id": "A-1001"}


def test_good_arguments_have_no_errors():
    assert check_arguments(SCHEMA, GOOD) == []
    assert check_arguments(SCHEMA, {**GOOD, "items": 2, "weight_kg": 1.5, "gift": False, "tags": []}) == []


def test_not_an_object():
    assert check_arguments(SCHEMA, ["subject"]) == ["arguments must be an object"]
    assert check_arguments(SCHEMA, None) == ["arguments must be an object"]


def test_missing_then_sorted_keys():
    errors = check_arguments(SCHEMA, {"urgent": True, "order_id": "1001", "subject": "Hi"})
    assert errors == [
        "missing required argument: priority",
        "order_id: does not match ^A-[0-9]{4}$",
        "subject: at least 5 characters",
        "unexpected argument: urgent",
    ]


def test_types_bools_are_not_numbers():
    errors = check_arguments(SCHEMA, {**GOOD, "items": True, "weight_kg": "2", "gift": 1, "tags": "a,b"})
    assert errors == ["gift: expected boolean", "items: expected integer", "tags: expected array", "weight_kg: expected number"]
    assert check_arguments(SCHEMA, {**GOOD, "weight_kg": 3}) == []          # an int is a number


def test_enum_and_limits():
    errors = check_arguments(SCHEMA, {"subject": "x" * 121, "priority": "high", "items": 0, "weight_kg": -1})
    assert errors == ["items: must be at least 1", "priority: must be one of low, normal, urgent",
                      "subject: at most 120 characters", "weight_kg: must be at least 0"]
    assert check_arguments(SCHEMA, {**GOOD, "items": 21}) == ["items: must be at most 20"]


def test_extra_keys_allowed_when_not_forbidden():
    open_schema = {"properties": {"q": {"type": "string"}}, "required": ["q"]}
    assert check_arguments(open_schema, {"q": "refunds", "debug": 1}) == []


def test_call_tool_results():
    calls = []

    def create_ticket(**kw):
        calls.append(kw)
        if kw["subject"].startswith("Test"):
            raise ValueError("Tickets cannot be created in test mode.")
        return {"ticket": "T-501", "priority": kw["priority"]}

    bad = call_tool(SCHEMA, {"subject": "Hi"}, create_ticket)
    assert bad == {"resultType": "complete", "isError": True, "content": [{"type": "text",
                   "text": "Invalid arguments: missing required argument: priority; subject: at least 5 characters"}]}
    assert calls == []
    ok = call_tool(SCHEMA, GOOD, create_ticket)
    assert ok["isError"] is False and ok["structuredContent"] == {"ticket": "T-501", "priority": "urgent"}
    assert ok["content"] == [{"type": "text", "text": '{"priority": "urgent", "ticket": "T-501"}'}]
    failed = call_tool(SCHEMA, {"subject": "Test ticket", "priority": "low"}, create_ticket)
    assert failed["isError"] is True and failed["content"][0]["text"] == "Tickets cannot be created in test mode."

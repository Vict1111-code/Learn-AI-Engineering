from solution import grade_step, summary, valid_args

SCHEMA = {
    "get_order": {"required": {"order_id": "str"}},
    "refund": {"required": {"order_id": "str", "amount": "float"}, "optional": {"reason": "str"}},
    "book_slot": {"required": {"clinic": "str", "day": "str", "seats": "int"}},
}
GET = {"tool": "get_order", "args": {"order_id": "K-1042"}}


def test_valid_args():
    assert valid_args(GET, SCHEMA) == []
    assert valid_args({"tool": "refund", "args": {"order_id": "K-1", "amount": 45}}, SCHEMA) == []
    bad = {"tool": "refund", "args": {"amount": "45", "note": "x"}}
    assert valid_args(bad, SCHEMA) == ["amount should be float", "missing order_id", "unexpected note"]
    assert valid_args({"tool": "delete_user", "args": {}}, SCHEMA) == ["unknown tool delete_user"]


def test_bool_is_not_a_number():
    call = {"tool": "book_slot", "args": {"clinic": "Yaba", "day": "Mon", "seats": True}}
    assert valid_args(call, SCHEMA) == ["seats should be int"]


def test_abstention():
    assert grade_step(None, None, SCHEMA) == "abstained correctly"
    assert grade_step(None, GET, SCHEMA) == "should have abstained"
    assert grade_step(GET, None, SCHEMA) == "missed call"


def test_grade_order():
    assert grade_step(GET, GET, SCHEMA) == "correct"
    assert grade_step(GET, {"tool": "refund", "args": {"order_id": "K-1042", "amount": 1.0}}, SCHEMA) == "wrong tool"
    assert grade_step(GET, {"tool": "get_order", "args": {"order_id": 1042}}, SCHEMA) == "invalid args"
    assert grade_step(GET, {"tool": "get_order", "args": {"order_id": "K-1043"}}, SCHEMA) == "wrong args"


def test_loose_string_args():
    exp = {"tool": "book_slot", "args": {"clinic": "Yaba", "day": "Mon", "seats": 1}}
    act = {"tool": "book_slot", "args": {"clinic": " yaba ", "day": "Mon", "seats": 1}}
    assert grade_step(exp, act, SCHEMA) == "wrong args"
    assert grade_step(exp, act, SCHEMA, loose=("clinic",)) == "correct"


def test_summary():
    grades = ["correct", "abstained correctly", "wrong args", "correct", "should have abstained"]
    assert summary(grades) == {"correct": 2, "abstained correctly": 1, "wrong args": 1,
                               "should have abstained": 1, "accuracy": 0.6}
    assert summary([]) == {"accuracy": 0.0}

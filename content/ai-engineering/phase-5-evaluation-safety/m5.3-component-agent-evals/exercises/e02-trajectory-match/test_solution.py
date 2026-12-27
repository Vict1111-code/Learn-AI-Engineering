from solution import any_order_match, exact_match, forbidden_calls, in_order_match, same_call, tool_scores

LOOKUP = {"tool": "get_order", "args": {"order_id": "K-1042"}}
POLICY = {"tool": "get_policy", "args": {"topic": "refunds"}}
REFUND = {"tool": "refund", "args": {"order_id": "K-1042", "amount": 45.0, "request_id": "r-77"}}
EXPECTED = [LOOKUP, POLICY, REFUND]


def call(tool, **args):
    return {"tool": tool, "args": args}


def test_same_call_with_ignored_keys():
    other_request = call("refund", order_id="K-1042", amount=45.0, request_id="r-91")
    assert not same_call(REFUND, other_request)
    assert same_call(REFUND, other_request, ignore={"request_id"})
    assert not same_call(REFUND, call("refund", order_id="K-1042", amount=54.0, request_id="r-77"))


def test_exact():
    assert exact_match(EXPECTED, [LOOKUP, POLICY, REFUND])
    assert not exact_match(EXPECTED, [LOOKUP, call("get_customer", id="C9"), POLICY, REFUND])


def test_in_order_allows_extra_calls():
    extra = [LOOKUP, call("get_customer", id="C9"), POLICY, REFUND]
    assert in_order_match(EXPECTED, extra)
    assert not in_order_match(EXPECTED, [LOOKUP, REFUND, POLICY])     # refunded before checking the policy
    assert not in_order_match(EXPECTED, [LOOKUP, POLICY])


def test_any_order():
    assert any_order_match(EXPECTED, [REFUND, POLICY, LOOKUP])
    assert not any_order_match([LOOKUP, LOOKUP], [LOOKUP, POLICY])     # each actual call is used once
    assert any_order_match([LOOKUP, LOOKUP], [LOOKUP, POLICY, LOOKUP])


def test_tool_scores():
    actual = [LOOKUP, LOOKUP, call("get_customer", id="C9"), REFUND]
    assert tool_scores(EXPECTED, actual) == {"precision": 0.5, "recall": 0.667}
    assert tool_scores([], []) == {"precision": 0.0, "recall": 0.0}


def test_forbidden():
    actual = [LOOKUP, call("delete_order", order_id="K-1042"), REFUND, call("delete_order", order_id="K-1")]
    assert forbidden_calls(actual, {"delete_order"}) == [actual[1], actual[3]]
    assert forbidden_calls(EXPECTED, {"delete_order"}) == []

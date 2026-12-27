import json

from solution import FALLBACK, run_conversation


def scripted(*turns):
    turns = list(turns)
    seen = []

    def model(messages):
        seen.append([dict(m) for m in messages])
        return turns.pop(0) if turns else {"role": "assistant", "text": "extra", "calls": [], "tokens": 1}
    model.seen = seen
    return model


def call(i, name, **args):
    return {"id": f"c{i}", "name": name, "args": args}


def turn(*calls, text="", tokens=100):
    return {"role": "assistant", "text": text, "calls": list(calls), "tokens": tokens}


def status(order_id):
    if order_id == "ORD-000000":
        raise TimeoutError("tracking service did not answer")
    return {"order_id": order_id, "status": "out for delivery"}


TOOLS = {"get_order_status": status, "list_orders": lambda customer: {"orders": ["ORD-554433", "ORD-120934"]}}


def test_happy_path():
    m = scripted(turn(call(1, "get_order_status", order_id="ORD-554433")), turn(text="It is on its way."))
    r = run_conversation(m, TOOLS, "where is ORD-554433?")
    assert r["status"] == "done" and r["answer"] == "It is on its way." and r["steps"] == 2 and r["tokens"] == 200
    tool_msg = r["messages"][2]
    assert tool_msg == {"role": "tool", "call_id": "c1", "is_error": False,
                        "content": json.dumps({"order_id": "ORD-554433", "status": "out for delivery"}, sort_keys=True)}
    assert len(m.seen[1]) == 3                      # the model saw the user, its own turn and the result


def test_parallel_calls_get_one_result_each_in_order():
    m = scripted(turn(call(1, "get_order_status", order_id="ORD-554433"), call(2, "list_orders", customer="C1")),
                 turn(text="done"))
    r = run_conversation(m, TOOLS, "q")
    tools = [x for x in r["messages"] if x["role"] == "tool"]
    assert [t["call_id"] for t in tools] == ["c1", "c2"] and not any(t["is_error"] for t in tools)


def test_errors_become_results():
    m = scripted(turn(call(1, "get_order_status", order_id="ORD-000000"), call(2, "cancel_everything")),
                 turn(text="Sorry, tracking is down."))
    r = run_conversation(m, TOOLS, "q")
    t1, t2 = [x for x in r["messages"] if x["role"] == "tool"]
    assert t1["is_error"] and json.loads(t1["content"]) == {"error": "TimeoutError: tracking service did not answer"}
    assert t2["is_error"] and json.loads(t2["content"]) == {"error": "unknown tool cancel_everything"}
    assert r["status"] == "done"


def test_repeated_calls_stop_the_loop():
    c = call(1, "get_order_status", order_id="ORD-554433")
    m = scripted(turn(c), turn({**c, "id": "c2"}), turn(text="never reached"))
    r = run_conversation(m, TOOLS, "q")
    assert r["status"] == "stuck" and r["answer"] == FALLBACK and r["steps"] == 2
    last = r["messages"][-1]
    assert last["call_id"] == "c2" and json.loads(last["content"]) == {"error": "repeated call: you already have this result"}


def test_a_new_call_beside_a_repeat_is_still_run():
    c = call(1, "get_order_status", order_id="ORD-554433")
    m = scripted(turn(c), turn({**c, "id": "c2"}, call(3, "list_orders", customer="C1")), turn(text="ok"))
    r = run_conversation(m, TOOLS, "q")
    assert r["status"] == "done" and r["steps"] == 3


def test_step_limit():
    m = scripted(*[turn(call(i, "get_order_status", order_id=f"ORD-{i:06d}")) for i in range(1, 10)])
    r = run_conversation(m, TOOLS, "q", max_steps=3)
    assert r["status"] == "step_limit" and r["steps"] == 3 and r["answer"] == FALLBACK


def test_token_limit():
    m = scripted(*[turn(call(i, "get_order_status", order_id=f"ORD-{i:06d}"), tokens=4000) for i in range(1, 10)])
    r = run_conversation(m, TOOLS, "q", max_tokens=10_000)
    assert r["status"] == "token_limit" and r["steps"] == 3 and r["tokens"] == 12_000

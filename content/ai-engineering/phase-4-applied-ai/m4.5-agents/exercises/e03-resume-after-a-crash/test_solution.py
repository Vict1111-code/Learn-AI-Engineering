import pytest
from solution import Crash, Executor


class EmailService:
    def __init__(self):
        self.sent, self.by_key = [], {}

    def send(self, to, body, key):
        if key in self.by_key:
            return self.by_key[key]
        self.sent.append((to, body))
        self.by_key[key] = {"message_id": f"m{len(self.sent)}"}
        return self.by_key[key]


def make_plan(email, calls):
    def collect(inp):
        calls.append("collect")
        return {"balance": 125000}

    def summarise(inp):
        calls.append("summarise")
        return f"Your balance is {inp['collect']['balance']} naira."

    def send(inp, key):
        calls.append("send")
        return email.send("client-7", inp["summarise"], key)
    return [{"id": "collect", "kind": "compute", "fn": collect},
            {"id": "summarise", "kind": "compute", "fn": summarise},
            {"id": "send", "kind": "effect", "fn": send}]


def test_runs_to_the_end_and_saves():
    store, email, calls = {}, EmailService(), []
    out = Executor("t1", make_plan(email, calls), store).run()
    assert out["send"] == {"message_id": "m1"} and calls == ["collect", "summarise", "send"]
    assert store["t1"]["done"]["summarise"] == "Your balance is 125000 naira." and store["t1"]["started"] == ["send"]


def test_key_is_stable():
    assert Executor("t1", [], {}).key("send") == "t1:send"


def test_resume_skips_finished_steps():
    store, email, calls = {}, EmailService(), []
    with pytest.raises(Crash):
        Executor("t1", make_plan(email, calls), store).run(crash_at=("summarise", "before"))
    assert list(store["t1"]["done"]) == ["collect"]
    calls.clear()
    Executor("t1", make_plan(email, calls), store).run()
    assert calls == ["summarise", "send"] and len(email.sent) == 1


def test_crash_after_sending_does_not_send_twice():
    store, email, calls = {}, EmailService(), []
    with pytest.raises(Crash):
        Executor("t1", make_plan(email, calls), store).run(crash_at=("send", "after"))
    assert len(email.sent) == 1 and "send" not in store["t1"]["done"] and store["t1"]["started"] == ["send"]
    out = Executor("t1", make_plan(email, calls), store).run()
    assert len(email.sent) == 1 and out["send"] == {"message_id": "m1"}


def test_crash_before_sending_sends_once_later():
    store, email, calls = {}, EmailService(), []
    with pytest.raises(Crash):
        Executor("t1", make_plan(email, calls), store).run(crash_at=("send", "before"))
    assert store["t1"]["started"] == ["send"] and email.sent == []
    Executor("t1", make_plan(email, calls), store).run()
    assert len(email.sent) == 1 and store["t1"]["started"] == ["send"]


def test_finished_task_does_nothing():
    store, email, calls = {}, EmailService(), []
    Executor("t1", make_plan(email, calls), store).run()
    calls.clear()
    Executor("t1", make_plan(email, calls), store).run()
    assert calls == []


def test_store_holds_a_copy():
    store, email, calls = {}, EmailService(), []
    ex = Executor("t1", make_plan(email, calls), store)
    ex.run()
    ex.state["done"]["collect"]["balance"] = 0
    assert store["t1"]["done"]["collect"]["balance"] == 125000

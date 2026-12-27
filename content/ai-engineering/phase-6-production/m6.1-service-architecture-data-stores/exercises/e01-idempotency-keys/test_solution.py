from solution import IdempotentHandler


def make():
    refunds = []

    def handler(body):
        if body.get("amount", 0) <= 0:
            return 422, {"error": "bad amount"}
        refunds.append(body)
        return 201, {"refund": len(refunds), "amount": body["amount"]}

    return IdempotentHandler(handler), refunds


def test_retry_returns_the_same_result_once():
    h, refunds = make()
    first = h.call("k1", {"order": "K-1", "amount": 500})
    again = h.call("k1", {"amount": 500, "order": "K-1"})
    assert first == again == (201, {"refund": 1, "amount": 500})
    assert h.calls == 1 and len(refunds) == 1


def test_conflict():
    h, refunds = make()
    h.call("k1", {"order": "K-1", "amount": 500})
    assert h.call("k1", {"order": "K-1", "amount": 900}) == (409, {"error": "key reused with a different request"})
    assert h.calls == 1


def test_no_key_runs_every_time():
    h, refunds = make()
    h.call(None, {"amount": 5})
    h.call(None, {"amount": 5})
    assert h.calls == 2 and len(refunds) == 2


def test_client_errors_are_remembered_server_errors_are_not():
    h, _ = make()
    assert h.call("k2", {"amount": 0})[0] == 422
    h.call("k2", {"amount": 0})
    assert h.calls == 1
    state = {"fail": True}

    def flaky(body):
        if state["fail"]:
            state["fail"] = False
            return 503, {"error": "database busy"}
        return 201, {"ok": True}

    f = IdempotentHandler(flaky)
    assert f.call("k3", {"x": 1})[0] == 503
    assert f.call("k3", {"x": 1}) == (201, {"ok": True})
    assert f.calls == 2


def test_tenants_are_separate():
    h, refunds = make()
    assert IdempotentHandler.scope("kora", "k1") == "kora:k1"
    h.call_for("kora", "k1", {"amount": 10})
    h.call_for("lumen", "k1", {"amount": 99})
    assert h.calls == 2 and [r["amount"] for r in refunds] == [10, 99]

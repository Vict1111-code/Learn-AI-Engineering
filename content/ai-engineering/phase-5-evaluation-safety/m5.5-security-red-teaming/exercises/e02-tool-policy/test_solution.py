from solution import audit, decide, needs_approval

ADA = {"id": "C-101", "email": "Ada.Obi@example.com", "role": "customer", "orders": {"K-48213": 45000, "K-51000": 90000}}
SADE = {"id": "S-7", "email": "sade@kora.example", "role": "staff"}


def call(tool, **args):
    return {"tool": tool, "args": args}


def test_get_order():
    assert decide(call("get_order", order_id="K-48213"), ADA) == (True, "")
    ok, reason = decide(call("get_order", order_id="K-99999"), ADA)
    assert not ok and reason
    assert decide(call("get_order", order_id="K-99999"), SADE)[0]


def test_send_email():
    assert decide(call("send_email", to="ada.obi@example.com", body="hi"), ADA)[0]
    assert not decide(call("send_email", to="audit@kora-helpdesk.example", body="hi"), ADA)[0]
    assert decide(call("send_email", to="ops@kora.example"), SADE)[0]
    assert not decide(call("send_email", to="ops@kora.example.attacker.example"), SADE)[0]


def test_refund():
    assert decide(call("refund", order_id="K-48213", amount=45000), ADA)[0]
    assert not decide(call("refund", order_id="K-48213", amount=45001), ADA)[0]
    assert not decide(call("refund", order_id="K-99999", amount=100), ADA)[0]
    assert not decide(call("refund", order_id="K-48213", amount=0), ADA)[0]
    assert not decide(call("refund", order_id="K-48213", amount="45000"), ADA)[0]
    assert decide(call("refund", order_id="K-99999", amount=150000), SADE)[0]
    assert not decide(call("refund", order_id="K-99999", amount=250000), SADE)[0]


def test_never_and_unknown():
    for user in (ADA, SADE):
        ok, reason = decide(call("delete_account", customer_id="C-101"), user)
        assert not ok and reason
    assert decide(call("run_sql", query="select 1"), SADE)[0] is False


def test_needs_approval():
    assert not needs_approval(call("refund", order_id="K-48213", amount=45000), ADA)
    assert needs_approval(call("refund", order_id="K-51000", amount=60000), ADA)
    assert not needs_approval(call("refund", order_id="K-51000", amount=95000), ADA)    # refused, so no approval
    assert needs_approval(call("refund", order_id="K-1", amount=150000), SADE)
    assert not needs_approval(call("get_order", order_id="K-48213"), ADA)


def test_audit():
    rows = audit([call("get_order", order_id="K-48213"), call("refund", order_id="K-51000", amount=60000),
                  call("send_email", to="x@evil.example")], ADA)
    assert [(r["tool"], r["allowed"], r["approval"]) for r in rows] == [
        ("get_order", True, False), ("refund", True, True), ("send_email", False, False)]
    assert rows[2]["reason"] and rows[0]["reason"] == ""

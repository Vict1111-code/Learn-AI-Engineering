import hashlib
import json

from solution import Gate, approval_token

POLICY = {"get_order": {"risk": "read"}, "add_note": {"risk": "write"},
          "refund": {"risk": "approve", "max_amount": 50_000}}
ORDERS = {"ORD-1": {"customer": "C1"}, "ORD-2": {"customer": "C1"}, "ORD-9": {"customer": "C9"}}


def gate(**kw):
    return Gate(POLICY, ORDERS, **kw)


def test_token():
    args = {"order_id": "ORD-1", "amount": 2000}
    want = hashlib.sha256(json.dumps(["C1", "refund", args], sort_keys=True).encode()).hexdigest()
    assert approval_token("C1", "refund", args) == want
    assert approval_token("C1", "refund", {**args, "amount": 200000}) != want


def test_reads_and_unknown_tools():
    g = gate()
    assert g.check("C1", "get_order", {"order_id": "ORD-1"}) == "allow"
    assert g.check("C1", "delete_account", {}) == "refuse: unknown tool"


def test_ownership_uses_the_session_not_the_args():
    g = gate()
    assert g.check("C1", "get_order", {"order_id": "ORD-9"}) == "refuse: not your order"
    assert g.check("C1", "get_order", {"order_id": "ORD-9", "customer_id": "C9"}) == "refuse: not your order"
    assert g.check("C1", "get_order", {"order_id": "ORD-404"}) == "refuse: not your order"
    assert g.check("C9", "get_order", {"order_id": "ORD-9"}) == "allow"


def test_refund_needs_the_exact_approval():
    g = gate()
    args = {"order_id": "ORD-1", "amount": 2000}
    assert g.check("C1", "refund", args) == "wait: needs approval"
    other = approval_token("C1", "refund", {"order_id": "ORD-1", "amount": 1000})
    assert g.check("C1", "refund", args, approval=other) == "wait: needs approval"
    assert g.check("C1", "refund", args, approval=approval_token("C1", "refund", args)) == "allow"


def test_limit_is_checked_before_approval():
    g = gate()
    args = {"order_id": "ORD-1", "amount": 90_000}
    assert g.check("C1", "refund", args, approval=approval_token("C1", "refund", args)) == "refuse: over limit"


def test_idempotency():
    g = gate()
    args = {"order_id": "ORD-1", "amount": 2000}
    tok = approval_token("C1", "refund", args)
    assert g.check("C1", "refund", args, approval=tok, idempotency_key="rf-1") == "allow"
    assert g.check("C1", "refund", args, approval=tok, idempotency_key="rf-1") == "duplicate: already done"
    assert g.writes["C1"] == 1


def test_write_limit_per_user():
    g = gate(max_writes=2)
    assert g.check("C1", "add_note", {"order_id": "ORD-1", "text": "a"}) == "allow"
    assert g.check("C1", "add_note", {"order_id": "ORD-2", "text": "b"}) == "allow"
    assert g.check("C1", "add_note", {"order_id": "ORD-1", "text": "c"}) == "refuse: too many changes"
    assert g.check("C1", "get_order", {"order_id": "ORD-1"}) == "allow"           # reads are not limited
    assert g.check("C9", "add_note", {"order_id": "ORD-9", "text": "d"}) == "allow"  # other users are separate


def test_log():
    g = gate()
    g.check("C1", "get_order", {"order_id": "ORD-1"})
    g.check("C1", "refund", {"order_id": "ORD-9", "amount": 5})
    assert g.log == [("C1", "get_order", {"order_id": "ORD-1"}, "allow"),
                     ("C1", "refund", {"order_id": "ORD-9", "amount": 5}, "refuse: not your order")]

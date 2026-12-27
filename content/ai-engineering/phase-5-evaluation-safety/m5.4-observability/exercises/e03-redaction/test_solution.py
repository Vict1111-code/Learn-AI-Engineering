from solution import leaks, redact, redact_record


def test_emails():
    assert redact("write to ada.obi+orders@mail.example.org today") == ("write to [EMAIL] today", 1)


def test_phone_formats():
    for p in ("+234 803 555 0142", "08035550142", "0703-555-0142", "(0809) 555 0142"):
        assert redact(f"call me on {p} please") == ("call me on [PHONE] please", 1), p


def test_keeps_order_ids_and_short_numbers():
    text = "Order K-48213 had 2 kettles, refund in 7 to 10 days, ref 20270104."
    assert redact(text) == (text, 0)


def test_mixed():
    text, n = redact("Order K-10001: ada@example.com, +234 803 555 0142, or 0703-555-0142.")
    assert text == "Order K-10001: [EMAIL], [PHONE], or [PHONE]."
    assert n == 3


def test_redact_record():
    rec = {"id": "t1", "ms": 1799021169000, "attrs": {"msg": "I'm on 08035550142", "tags": ["ok", "x@y.co"], "n": 3}}
    assert redact_record(rec) == {"id": "t1", "ms": 1799021169000,
                                  "attrs": {"msg": "I'm on [PHONE]", "tags": ["ok", "[EMAIL]"], "n": 3}}
    assert rec["attrs"]["msg"] == "I'm on 08035550142"


def test_leaks():
    rows = [{"a": "fine K-12345"}, {"a": {"b": ["call 0803 555 0142"]}}, {"a": "x@y.co"}]
    assert leaks(rows) == 2
    assert leaks([redact_record(r) for r in rows]) == 0

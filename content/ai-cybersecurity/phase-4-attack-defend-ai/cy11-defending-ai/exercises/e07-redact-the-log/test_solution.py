from solution import redact


def test_redacts_all_three():
    line = "req=42 to=alice@example.com key=sk-ABCD1234efgh card=4111111111111111"
    out = redact(line)
    assert "[EMAIL]" in out and "[KEY]" in out and "[CARD]" in out
    assert "alice@example.com" not in out
    assert "sk-ABCD1234efgh" not in out
    assert "4111111111111111" not in out


def test_keeps_request_id_and_action():
    out = redact("req=42 tool=send_email note=hi")
    assert "req=42" in out and "send_email" in out

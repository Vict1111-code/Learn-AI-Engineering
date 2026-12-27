from solution import redact


def test_password():
    assert redact("Logged in with password=hunter2 ok") == "Logged in with password: [redacted] ok"


def test_token_and_api_key():
    assert "[redacted]" in redact("token: abc123")
    assert "abc123" not in redact("token: abc123")
    assert "[redacted]" in redact("API_KEY = zzz999")
    assert "zzz999" not in redact("API_KEY = zzz999")


def test_bearer():
    out = redact("Authorization: Bearer eyAbC.dEf.ghi")
    assert out == "Authorization: Bearer [redacted]"


def test_ordinary_text_untouched():
    assert redact("Order 124 and member 55 found the admin page.") == "Order 124 and member 55 found the admin page."


def test_several_at_once():
    out = redact("password: p1, token=t2, note: fine")
    assert "p1" not in out and "t2" not in out and "note: fine" in out

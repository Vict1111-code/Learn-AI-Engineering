from solution import scan_text


def test_aws_key_detected():
    out = scan_text("x = 1\nkey = AKIAABCDEFGHIJKLMNOP\n")
    assert {"line": 2, "kind": "aws_access_key"} in out


def test_private_key_header():
    assert scan_text("-----BEGIN RSA PRIVATE KEY-----")[0]["kind"] == "private_key"


def test_generic_secret_detected():
    out = scan_text('api_key = "k9s8d7f6g5h4j3l2"')
    assert out == [{"line": 1, "kind": "generic_secret"}]


def test_placeholders_and_short_values_ignored():
    assert scan_text('api_key = "your_api_key_here"') == []
    assert scan_text('token = "changeme-please-now"') == []
    assert scan_text('password = "short"') == []
    assert scan_text('secret = "<paste secret here>"') == []


def test_findings_do_not_leak_value():
    out = scan_text('token = "k9s8d7f6g5h4j3l2"')
    assert "k9s8d7f6g5h4j3l2" not in str(out)


def test_clean_text():
    assert scan_text("name = 'ada'\nprint('hello')") == []

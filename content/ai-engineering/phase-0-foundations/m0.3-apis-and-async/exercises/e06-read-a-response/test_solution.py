import pytest
from solution import decide, parse_response

RAW_503 = ("HTTP/1.1 503 Service Unavailable\r\n"
           "Content-Type: text/html\r\n"
           "Retry-After: 30\r\n"
           "Set-Cookie: a=1\r\n"
           "set-cookie: b=2\r\n"
           "\r\n"
           "<h1>Back soon</h1>\r\n\r\nsecond paragraph")


def test_parse_a_503():
    r = parse_response(RAW_503)
    assert r["status"] == 503 and r["reason"] == "Service Unavailable"
    assert r["headers"] == {"content-type": "text/html", "retry-after": "30", "set-cookie": "a=1, b=2"}
    assert r["body"] == "<h1>Back soon</h1>\n\nsecond paragraph"


def test_plain_newlines_and_an_empty_body():
    r = parse_response("HTTP/1.1 204 No Content\nX-Request-Id:  abc-123 \n\n")
    assert r == {"status": 204, "reason": "No Content", "headers": {"x-request-id": "abc-123"}, "body": ""}


@pytest.mark.parametrize("raw", ["HTTP/2 200 OK\n\n", "HTTP/1.1 20 OK\n\n", "hello\n\n",
                                 "HTTP/1.1 200 OK\nno colon here\n\nbody"])
def test_broken_responses(raw):
    with pytest.raises(ValueError):
        parse_response(raw)


def resp(status, **headers):
    return {"status": status, "reason": "", "headers": headers, "body": ""}


def test_success_and_permanent_failures():
    assert decide(resp(200), 1) == ("done", None)
    assert decide(resp(201), 3) == ("done", None)
    for code in (400, 401, 403, 404, 422, 301):
        assert decide(resp(code), 1) == ("stop", f"status {code}")


def test_backoff_doubles():
    assert decide(resp(503), 1) == ("retry", 0.5)
    assert decide(resp(500), 2) == ("retry", 1.0)
    assert decide(resp(502), 3, max_attempts=5) == ("retry", 2.0)


def test_retry_after_wins_and_is_capped():
    assert decide(parse_response(RAW_503), 1) == ("retry", 30.0)
    assert decide(resp(429, **{"retry-after": "120"}), 1) == ("give up", "server asks to wait 120 s")
    # a date is not a number of seconds: fall back to backoff
    assert decide(resp(429, **{"retry-after": "Wed, 21 Oct 2026 07:28:00 GMT"}), 2) == ("retry", 1.0)


def test_give_up_after_the_last_attempt():
    assert decide(resp(503), 3) == ("give up", "status 503 after 3 attempts")
    assert decide(resp(429, **{"retry-after": "1"}), 2, max_attempts=2) == ("give up", "status 429 after 2 attempts")

import pytest
from solution import APIError, backoff_delay, call_with_retries, should_retry


def script(*steps):
    """A fake API call: each step is an error to raise or a value to return."""
    calls = []

    def call():
        step = steps[len(calls)]
        calls.append(step)
        if isinstance(step, Exception):
            raise step
        return step
    return call, calls


def run(call, **kw):
    waits = []
    result = call_with_retries(call, sleep=waits.append, rand=lambda: 1.0, **kw)
    return result, waits


def test_which_errors_to_retry():
    for s in (None, 408, 409, 429, 500, 502, 503, 529):
        assert should_retry(APIError(s)), s
    for s in (400, 401, 403, 404, 413, 422):
        assert not should_retry(APIError(s)), s


def test_backoff_doubles_up_to_the_cap():
    assert [backoff_delay(a, rand=lambda: 1.0) for a in range(6)] == [0.5, 1.0, 2.0, 4.0, 8.0, 8.0]
    assert backoff_delay(2, rand=lambda: 0.0) == 1.0
    assert backoff_delay(0, base=1.0, cap=0.25, rand=lambda: 1.0) == 0.25


def test_success_needs_no_wait():
    call, calls = script("hello")
    assert run(call) == ("hello", []) and len(calls) == 1


def test_retries_then_succeeds():
    call, calls = script(APIError(503), APIError(None), "ok")
    result, waits = run(call)
    assert result == "ok" and waits == [0.5, 1.0] and len(calls) == 3


def test_gives_up_after_max_retries():
    call, calls = script(APIError(500), APIError(500), APIError(502), "never")
    with pytest.raises(APIError) as e:
        run(call)
    assert e.value.status == 502 and len(calls) == 3


def test_does_not_retry_a_bad_request():
    call, calls = script(APIError(400), "never")
    with pytest.raises(APIError) as e:
        run(call)
    assert e.value.status == 400 and len(calls) == 1


def test_respects_retry_after():
    call, calls = script(APIError(429, retry_after=3.0), APIError(429, retry_after=0.1), "ok")
    assert run(call) == ("ok", [3.0, 1.0])


def test_stops_when_the_wait_would_be_too_long():
    call, calls = script(APIError(429, retry_after=20.0), APIError(429, retry_after=20.0), "never")
    waits = []
    with pytest.raises(APIError):
        call_with_retries(call, sleep=waits.append, rand=lambda: 1.0, max_wait=30.0)
    assert waits == [20.0] and len(calls) == 2


def test_more_retries_when_asked():
    call, calls = script(*[APIError(503)] * 4, "ok")
    assert run(call, max_retries=4) == ("ok", [0.5, 1.0, 2.0, 4.0])
    call, calls = script(APIError(503), "ok")
    with pytest.raises(APIError):
        run(call, max_retries=0)

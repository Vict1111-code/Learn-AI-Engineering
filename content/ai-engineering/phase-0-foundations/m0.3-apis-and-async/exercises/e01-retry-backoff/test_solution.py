import asyncio
import pytest
from solution import retry


def run(coro):
    return asyncio.run(coro)


def make_flaky(fail_times, exc=ConnectionError):
    calls = {"n": 0}

    async def fn():
        calls["n"] += 1
        if calls["n"] <= fail_times:
            raise exc("boom")
        return "ok"
    return fn, calls


def test_success_first_try_no_sleep():
    waits = []
    async def fake_sleep(s): waits.append(s)
    fn, calls = make_flaky(0)
    assert run(retry(fn, sleep=fake_sleep)) == "ok"
    assert calls["n"] == 1 and waits == []


def test_backoff_schedule():
    waits = []
    async def fake_sleep(s): waits.append(s)
    fn, calls = make_flaky(2)
    assert run(retry(fn, attempts=4, base_delay=0.5, factor=2.0, sleep=fake_sleep)) == "ok"
    assert waits == [0.5, 1.0] and calls["n"] == 3


def test_gives_up_and_reraises_last_error():
    async def fake_sleep(s): pass
    fn, calls = make_flaky(10)
    with pytest.raises(ConnectionError):
        run(retry(fn, attempts=3, sleep=fake_sleep))
    assert calls["n"] == 3


def test_does_not_wait_after_final_attempt():
    waits = []
    async def fake_sleep(s): waits.append(s)
    fn, _ = make_flaky(10)
    with pytest.raises(ConnectionError):
        run(retry(fn, attempts=3, sleep=fake_sleep))
    assert len(waits) == 2


def test_other_exceptions_not_retried():
    waits = []
    async def fake_sleep(s): waits.append(s)
    fn, calls = make_flaky(5, exc=KeyError)
    with pytest.raises(KeyError):
        run(retry(fn, retry_on=(ConnectionError,), sleep=fake_sleep))
    assert calls["n"] == 1 and waits == []

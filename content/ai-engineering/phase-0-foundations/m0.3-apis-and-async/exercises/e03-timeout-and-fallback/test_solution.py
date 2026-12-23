import asyncio
import pytest
from solution import with_timeout


def test_fast_call_returns_value():
    async def fn():
        return 5
    assert asyncio.run(with_timeout(fn, 1.0, default=-1)) == 5


def test_slow_call_returns_default_and_is_cancelled():
    state = {"finished": False}

    async def fn():
        await asyncio.sleep(0.5)
        state["finished"] = True
        return 1

    async def main():
        out = await with_timeout(fn, 0.01, default="fallback")
        await asyncio.sleep(0.6)
        return out

    assert asyncio.run(main()) == "fallback"
    assert state["finished"] is False


def test_real_error_propagates():
    async def fn():
        raise ValueError("bug")
    with pytest.raises(ValueError):
        asyncio.run(with_timeout(fn, 1.0))

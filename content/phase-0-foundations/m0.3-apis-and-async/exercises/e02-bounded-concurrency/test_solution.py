import asyncio
import pytest
from solution import gather_limited


def test_limit_is_respected_and_order_kept():
    state = {"now": 0, "peak": 0}

    def make(i):
        async def job():
            state["now"] += 1
            state["peak"] = max(state["peak"], state["now"])
            await asyncio.sleep(0.01)
            state["now"] -= 1
            return i
        return job

    out = asyncio.run(gather_limited([make(i) for i in range(12)], limit=3))
    assert out == list(range(12))
    assert state["peak"] == 3


def test_limit_one_is_sequential():
    state = {"now": 0, "peak": 0}

    def make(i):
        async def job():
            state["now"] += 1
            state["peak"] = max(state["peak"], state["now"])
            await asyncio.sleep(0)
            state["now"] -= 1
            return i
        return job

    asyncio.run(gather_limited([make(i) for i in range(5)], limit=1))
    assert state["peak"] == 1


def test_exception_propagates():
    async def ok(): return 1
    async def bad(): raise RuntimeError("x")
    with pytest.raises(RuntimeError):
        asyncio.run(gather_limited([ok, bad, ok], limit=2))


def test_bad_limit():
    with pytest.raises(ValueError):
        asyncio.run(gather_limited([], limit=0))


def test_empty_list():
    assert asyncio.run(gather_limited([], limit=2)) == []

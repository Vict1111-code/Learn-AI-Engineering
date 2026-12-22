import asyncio


async def with_timeout(fn, seconds, default=None):
    try:
        return await asyncio.wait_for(fn(), timeout=seconds)
    except asyncio.TimeoutError:
        return default

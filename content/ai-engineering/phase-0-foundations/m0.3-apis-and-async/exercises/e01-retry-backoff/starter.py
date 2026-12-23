import asyncio


async def retry(fn, *, attempts=3, base_delay=0.5, factor=2.0, retry_on=(Exception,), sleep=asyncio.sleep):
    raise NotImplementedError

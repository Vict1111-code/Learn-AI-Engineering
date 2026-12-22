import asyncio


async def retry(fn, *, attempts=3, base_delay=0.5, factor=2.0, retry_on=(Exception,), sleep=asyncio.sleep):
    last = None
    for k in range(attempts):
        try:
            return await fn()
        except retry_on as e:
            last = e
            if k < attempts - 1:
                await sleep(base_delay * factor ** k)
    raise last

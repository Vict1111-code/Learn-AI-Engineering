import asyncio


class IdempotentHandler:
    def __init__(self, process):
        self.process = process
        self._seen = {}          # key -> (body, future)

    async def handle(self, key, body):
        if key is None:
            return await self.process(body)
        if key in self._seen:
            first_body, fut = self._seen[key]
            if first_body != body:
                raise ValueError("this idempotency key was used for another request")
            return await asyncio.shield(fut)
        fut = asyncio.get_running_loop().create_future()
        self._seen[key] = (body, fut)
        try:
            result = await self.process(body)
        except BaseException as e:
            del self._seen[key]
            fut.set_exception(e)
            fut.exception()      # mark it as read, so asyncio does not warn when nobody else waited
            raise
        fut.set_result(result)
        return result

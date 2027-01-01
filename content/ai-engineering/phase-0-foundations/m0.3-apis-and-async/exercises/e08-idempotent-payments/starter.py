import asyncio


class IdempotentHandler:
    def __init__(self, process):
        self.process = process

    async def handle(self, key, body):
        return await self.process(body)

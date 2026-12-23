# E02. Ask many questions, but politely
**Scenario.** You must fetch data for 200 cities. Firing 200 requests at once gets you blocked; doing them one at a time takes forever.

**Task.** Implement `async def gather_limited(coros_factories, limit)` where `coros_factories` is a list of zero-argument callables, each returning a coroutine. Run them with at most `limit` running at the same time, and return results **in the original order**. If any task raises, propagate the first exception (remaining tasks may be cancelled).

Use `asyncio.Semaphore`. `limit` must be at least 1, otherwise raise `ValueError`.

**What if** you create all coroutines up front and forget the semaphore? Everything starts together and the limit means nothing.

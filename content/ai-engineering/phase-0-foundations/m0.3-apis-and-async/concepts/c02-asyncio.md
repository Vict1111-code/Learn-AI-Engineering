---
id: c02
title: async and await, and the event loop
minutes: 45
---

## In plain words

A good waiter in a busy restaurant does not stand at the kitchen door waiting for one plate. They take an order, pass it to the kitchen, and serve another table while the soup cooks. asyncio is that waiter: one worker, many orders in progress, moving to another table whenever one order has to wait. It helps when the time goes in waiting, like waiting for an answer from another computer. It does not help when the work itself is heavy, like grinding pepper by hand. The one thing to remember: the waiter can only move to another table at the places where your code says `await`.

## Concept

Waiting is the main cost in API work. While your program waits for a response (often hundreds of milliseconds, sometimes seconds for an AI model), the CPU is idle. **Asynchronous programming** lets one thread start a request, put it aside while it waits, and use the time to start or finish other work. Python's `asyncio` does this with an **event loop** that runs many **coroutines** and switches between them whenever one hits an `await`.

This is *concurrency* (many things in progress) rather than *parallelism* (many things executing at the same instant). It makes I/O-bound programs, such as ones calling APIs, dramatically faster. It does nothing for CPU-bound work such as crunching numbers; for that you use processes or vectorised libraries.

## Deep dive

**Coroutines.** `async def f(): ...` defines a coroutine function. Calling it returns a coroutine object that has not started. You run it by `await`ing it inside another coroutine, or by handing it to the loop with `asyncio.run(f())`. `await` means: "run this, and while it is waiting on I/O, let others run."

**Tasks and gather.** `asyncio.create_task(coro)` schedules a coroutine to run concurrently and returns a Task. `await asyncio.gather(a(), b(), c())` runs several together and returns their results in order. Ten requests that each take 1 second take about 1 second with `gather`, not 10.

**The golden rule: never block the loop.** Inside a coroutine, `time.sleep(5)` or a blocking `requests.get(...)` freezes *every* coroutine for that time, because the loop only switches at `await`. Use `await asyncio.sleep(5)` and async libraries such as `httpx.AsyncClient`. If you must call blocking code, use `await asyncio.to_thread(func)`.

**Limiting concurrency.** Running 1,000 requests at once will exhaust connections or trigger rate limits. An `asyncio.Semaphore(n)` lets at most `n` coroutines through a section at a time. This is the idea behind exercise E02.

**Timeouts and cancellation.** `asyncio.wait_for(coro, timeout=2)` raises `TimeoutError` and cancels the inner coroutine if it takes too long. Cancellation is delivered as an exception (`CancelledError`) at the next `await`; write `try/finally` so resources are released.

**Errors in gather.** By default `gather` raises the first exception; the others keep running. `return_exceptions=True` returns exceptions as results so you can handle each. Decide deliberately which you want.

**Common trap: forgetting to await.** Calling `fetch()` without `await` just creates a coroutine object and runs nothing; Python warns "coroutine was never awaited". Treat that warning as a bug.

## Technical example

```python
import asyncio, httpx

async def fetch(client: httpx.AsyncClient, url: str) -> int:
    r = await client.get(url, timeout=5)
    return r.status_code

async def main(urls: list[str]) -> list[int]:
    sem = asyncio.Semaphore(5)                       # at most 5 at a time
    async with httpx.AsyncClient() as client:
        async def one(u: str) -> int:
            async with sem:
                return await fetch(client, u)
        return await asyncio.gather(*(one(u) for u in urls))

# asyncio.run(main(urls))
```

## Real-life scenario

A support tool summarises 200 customer tickets with an AI model, one call each. Done in a plain loop at 3 seconds per call it takes 10 minutes, and the support lead gives up waiting. With async and a limit of 10 at a time it takes about a minute.

*What if there is no limit?* Two hundred simultaneous calls hit the provider's rate limit, most return `429`, and the job finishes with half the tickets missing. The limit, plus retry on `429`, is what makes the fast version also the correct one.

## Common mistakes

- Using `time.sleep` or `requests` inside `async def`.
- Starting thousands of tasks with no limit.
- Forgetting `await`.
- Catching `Exception` around everything and swallowing `CancelledError`.

## Check yourself

1. Why is `asyncio` not faster for a loop that only does arithmetic?
2. What does `await` do besides getting a value?
3. How do you run 100 jobs with at most 8 at once?
4. What happens if you call `time.sleep(10)` inside a coroutine?

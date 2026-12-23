# Worked examples: APIs and async

## Example 1. Sequential versus concurrent, with numbers

```python
import asyncio, time

async def fake_call(i):           # stands for an API call that takes 1 second
    await asyncio.sleep(1)
    return i

async def sequential():
    return [await fake_call(i) for i in range(10)]          # about 10 s

async def concurrent():
    return await asyncio.gather(*(fake_call(i) for i in range(10)))   # about 1 s

for f in (sequential, concurrent):
    t = time.perf_counter(); asyncio.run(f()); print(f.__name__, round(time.perf_counter() - t, 1), "s")
```

**Scenario.** Ten products need a live price from a supplier's API. Sequentially a shopper waits 10 seconds for a page; concurrently, about 1 second. *What if you accidentally use `time.sleep(1)` in `fake_call`?* Both versions take 10 seconds because you blocked the loop.

## Example 2. The retry that made an outage worse

A mobile app retries immediately, up to 10 times, on any failure. When the server has a 30-second blip, 100,000 phones send 1,000,000 requests in half a minute. The server cannot recover because the retries keep it overloaded.

The fixed version retries 3 times, waits 0.5, 1, 2 seconds with jitter, honours `Retry-After`, and gives up with a friendly message. The same blip causes about 300,000 requests spread over a longer window, and the server recovers.

## Example 3. Idempotency keys

```text
POST /transfers   Idempotency-Key: 7f3a...   {"to": "ada", "amount": 5000}
```

Sending this twice with the same key makes the server return the first result instead of transferring twice. **Scenario:** a bank's mobile client times out on a transfer at a poor network location in Otukpo. The client retries with the same key. The money moves once. *Without the key,* the customer is debited twice and phones the bank.

## Example 4. A fake clock in a test

```python
# not runnable: fragment
class FakeClock:
    def __init__(self): self.t = 0.0
    def __call__(self): return self.t

clock = FakeClock()
bucket = TokenBucket(capacity=2, refill_per_sec=1, clock=clock)
assert bucket.try_acquire(2) and not bucket.try_acquire()
clock.t += 1.0                    # pretend a second passed, instantly
assert bucket.try_acquire()
```

The test runs in microseconds but covers behaviour that would take seconds in real time.

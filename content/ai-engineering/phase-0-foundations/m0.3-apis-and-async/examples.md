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

## Example 5. Watch the waiter switch tables

Two fake API calls, one slow and one fast, run together. Each prints when it starts and when its answer arrives. The printed order shows where the event loop switches: exactly at the `await`.

```python
import asyncio

log = []


async def call(name, seconds):
    log.append(f"{name} sends its request")
    await asyncio.sleep(seconds)              # the loop is free while we wait
    log.append(f"{name} has its answer")
    return name.upper()


async def main():
    results = await asyncio.gather(call("prices", 0.05), call("stock", 0.01))
    log.append(f"gather returns {results}")


asyncio.run(main())
print("\n".join(log))
```

It prints:

```text
prices sends its request
stock sends its request
stock has its answer
prices has its answer
gather returns ['PRICES', 'STOCK']
```

`stock` answers first, because its wait is shorter, yet `gather` returns the results in the order you asked for them. You never have to sort them back.

**Scenario.** A product page needs the price and the stock level from two services. *What if* `call` used `time.sleep` instead of `await asyncio.sleep`? The loop could not switch: "stock" would only send its request after "prices" had its answer, and the page would take the sum of the two waits instead of the longer one.

## Example 6. A limit of two at a time

Ten cities, but the weather API allows only two requests at the same moment. A semaphore is a bowl with two tickets: a call must take a ticket before it starts and puts it back when it ends.

```python
import asyncio

in_flight = 0
busiest = 0


async def weather(city, gate):
    global in_flight, busiest
    async with gate:
        in_flight += 1
        busiest = max(busiest, in_flight)
        await asyncio.sleep(0.01)
        in_flight -= 1
        return f"{city}: 31°C"


async def main():
    gate = asyncio.Semaphore(2)
    cities = ["Kano", "Jos", "Lagos", "Enugu", "Warri", "Yola", "Ilorin", "Bauchi", "Ibadan", "Owerri"]
    return await asyncio.gather(*(weather(c, gate) for c in cities))


answers = asyncio.run(main())
print(len(answers), "answers, first three:", answers[:3])
print("most requests at the same time:", busiest)
```

It prints:

```text
10 answers, first three: ['Kano: 31°C', 'Jos: 31°C', 'Lagos: 31°C']
most requests at the same time: 2
```

All ten coroutines are created at once, but only two can be inside `async with gate` together. The answers still come back in the order of the list.

**Scenario.** You fetch the forecast for 774 local government areas. *What if* you drop the semaphore? 774 requests leave in the same instant, the provider answers most of them with `429`, and it may block your key for the rest of the day.

## Example 7. A retry with a fake clock

The server below fails twice with `503` and then succeeds. The retry loop is the one from exercise 1, and the `sleep` it uses is a fake that only writes down how long it was asked to wait. The whole test takes no time at all.

```python
import asyncio

answers = iter([503, 503, 200])
waits = []


async def fake_sleep(seconds):
    waits.append(seconds)


async def get_status():
    status = next(answers)
    if status != 200:
        raise ConnectionError(f"status {status}")
    return status


async def retry(fn, attempts=4, base=0.5, sleep=asyncio.sleep):
    for k in range(attempts):
        try:
            return await fn()
        except ConnectionError as e:
            print(f"try {k + 1} failed: {e}")
            if k == attempts - 1:
                raise
            await sleep(base * 2 ** k)


print("result:", asyncio.run(retry(get_status, sleep=fake_sleep)))
print("waited:", waits, "=", sum(waits), "seconds in real life")
```

It prints:

```text
try 1 failed: status 503
try 2 failed: status 503
result: 200
waited: [0.5, 1.0] = 1.5 seconds in real life
```

The waits double: 0.5, then 1.0. In production you would also add a little random jitter, and read `Retry-After` when the server sends it.

**Scenario.** The courier's API restarts for a few seconds every night. *What if* the client did not retry at all? Every parcel looked up in those seconds would show an error to a customer, for a problem that fixes itself in a second.

## Example 8. Show the page without the slow part

The checkout page asks a recommendation service for suggestions, but it will not wait more than 50 milliseconds for them. `asyncio.wait_for` cancels the slow call and the page goes on with a fallback.

```python
import asyncio


async def recommend(delay):
    await asyncio.sleep(delay)
    return ["chin chin", "zobo"]


async def with_timeout(coro, seconds, default):
    try:
        return await asyncio.wait_for(coro, seconds)
    except asyncio.TimeoutError:
        return default


async def page(delay):
    suggestions = await with_timeout(recommend(delay), 0.05, default=[])
    return f"checkout page with {len(suggestions)} suggestions"


print(asyncio.run(page(0.01)))
print(asyncio.run(page(0.5)))
```

It prints:

```text
checkout page with 2 suggestions
checkout page with 0 suggestions
```

The second page did not wait half a second: it gave up at 50 milliseconds and showed no suggestions, which is better than a customer staring at a spinner.

**Scenario.** On a busy Friday the recommender slows down. *What if* the checkout waited for it without a timeout? Every slow suggestion would become a slow payment, and some customers would leave with a full basket. Only wait on the parts the customer cannot do without.

# E08. Spend the deadline on plan B

**Scenario.** A Kora Assist customer waits at most 8 seconds for an answer. The old code gave the primary model 30 seconds and then tried the fallback, so during an outage every customer waited 30 seconds and got nothing. Lesson 2's rule is to start from the deadline and share it out: retrieval gets a little, the primary gets most, and whatever is left goes to the fallback, minus a small margin to send the reply. You write the function that does this for any chain of providers. Providers here are plain functions, and a fake clock adds up the time, so nothing really waits.

Only the Python standard library is needed.

**Task.** In `solution.py`. A chain is a list of `(name, limit)` pairs: each step's own maximum timeout in seconds, in the order you try them.

- `timeouts(deadline, chain, margin=0.1)`: the timeout each step gets **if every step before it used its full timeout**: `min(limit, left - margin)` rounded to 3 places (so that tiny floating-point leftovers count as nothing), where `left` is the deadline minus the timeouts of the steps before. Stop at the first step that would get 0 or less, and leave it and the rest out. Return a list of `(name, timeout)`.
- `attempt(fn, timeout)`: `fn(timeout)` returns `(status, seconds)`: `"ok"` or `"error"`, and how long the call took. If `seconds` is more than `timeout`, the caller stopped waiting: return `("timeout", timeout)`. Otherwise return what `fn` returned.
- `answer(deadline, providers, margin=0.1)`: `providers` is a list of `(name, limit, fn)`. Try them in order. Each one gets `min(limit, left - margin)`, rounded to 3 places, from what is **really** left (a fast error leaves more time for the next one); stop when that is 0 or less. Return a dict: `by` (the name that answered, or `None`), `elapsed` (seconds used, rounded to 3) and `tried` (a list of `(name, status)`).

**Why this is a piece of the project.** The project's `Policy.handle` decides, for each request, which providers to call and with which timeouts, within 8 seconds. This function is the core of it; the circuit breaker of exercise 2 decides which providers are in the list.

**What if** the primary errors at once instead of timing out? Then almost the whole deadline is still there, and the fallback gets its full limit. That is why `answer` works from the time really left, while `timeouts` plans for the worst case.

**What if** there is no time left for the fallback? Then the honest thing is a quick, clear error that says to try again, within the deadline, not an answer that arrives after the customer has closed the app.

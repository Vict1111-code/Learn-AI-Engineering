# E07. Retry, but inside the time budget

**Scenario.** Kora's API gives every chat request 30 seconds. The model provider sometimes answers `503` for a few seconds, or `429` with "try again in 3 seconds", and sometimes it just hangs. Tunde's first retry loop tried four times with a 6-second timeout each and fixed waits, and lesson 1 showed that the worst case is over 31 seconds: the user was already gone when the fourth try started. You write the loop that retries what is worth retrying, waits longer each time with jitter, and **never plans past the deadline**.

Only the Python standard library is needed. No real time passes: the tests give you a fake `clock` and `sleep`.

**Task.** In `solution.py`.

- `backoff(attempt, base=0.5, cap=8.0)`: the longest wait after failed attempt number `attempt` (counted from 1): `min(cap, base * 2 ** (attempt - 1))`, so 0.5, 1, 2, 4, 8, 8, ... seconds.
- `call_with_retries(call, max_retries, attempt_timeout, budget, clock, sleep, base=0.5, cap=8.0, rand=random.random)`:
  - `call(timeout)` makes one attempt and returns `(status, body)`. `clock()` gives the time in seconds; `sleep(s)` waits. `rand()` returns a number from 0 to 1.
  - Note the start time. Before each attempt, compute the time left, `budget - (clock() - start)`. If none is left, stop. Otherwise call with `min(attempt_timeout, time left)`, so the last try never runs past the deadline.
  - Stop at once if the status is not one of `429, 500, 502, 503, 504` (success, or an error that will not change, such as `400` or `401`), or if this was attempt number `max_retries + 1`.
  - Otherwise the wait is `rand() * backoff(attempts, base, cap)` ("full jitter"). For a `429` whose body has `"retry_after"`, wait at least that many seconds.
  - If the time used so far plus the wait would reach the budget or go past it, stop now instead of sleeping. Otherwise sleep and try again.
  - Return `{"status", "body", "attempts"}` with the last answer. If no attempt was made at all, the answer is `504` with `{"error": "deadline exceeded"}`.

**Why this is a piece of the project.** The project's fake model never fails, but a real one will. This loop goes around the one place in `app.py` that calls the model, and the time budget is the one from your project's design notes.

**What if** a thousand phones lost their connection at the same second and all retried after exactly 1, 2 and 4 seconds? They would hit the provider together three more times. The random part of the wait spreads them out, which is why every good retry library uses jitter.

**What if** you also retried `400 Bad Request`? The same broken request would fail in the same way four times, and you would pay for four calls and make the user wait four times as long for the same error.

*Adapted from the 01 Edu subject [Keep Trying Or Giveup](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-js/quest-05-asynchronous-javascript-and-apis/keep-trying-or-giveup), rewritten for this course.*

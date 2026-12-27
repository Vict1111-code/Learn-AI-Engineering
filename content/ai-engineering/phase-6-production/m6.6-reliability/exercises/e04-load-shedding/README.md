# E04. Shedding load before it sheds you

**Scenario.** A marketing email goes out and Kora Assist gets five times its usual traffic. The model provider allows only so many calls a second. Accepting everything means every request waits in a growing queue and most of them time out, so nobody is served. **Load shedding** turns some requests away at once, cheaply, so the rest are served well, and it chooses which: a customer in the middle of checkout matters more than a background summary job.

Only the Python standard library is needed. Time is passed in.

**Task.** In `solution.py`, write `Shedder(rate, burst, reserve=0.2)`, a **token bucket** with priorities.

- The bucket holds at most `burst` tokens and starts full. It refills at `rate` tokens per second, continuously, up to `burst`.
- `admit(priority, now)`: refill for the time since the last call, then decide. Priorities are `"critical"`, `"normal"` and `"background"`.
  - `"critical"` is admitted if at least 1 token is left;
  - `"normal"` only if, after taking its token, at least `reserve * burst` tokens would still be left;
  - `"background"` only if, after taking its token, at least half of `burst` would still be left.
  An admitted request takes 1 token and returns `True`; a refused one takes nothing and returns `False`.
- `tokens(now)`: the tokens available at `now` after refilling, rounded to 3 places (for tests and dashboards).
- `stats`: a dict counting admitted and shed requests per priority, as `{"critical": [admitted, shed], "normal": [...], "background": [...]}`.

**What if** you shed nothing and let a queue absorb the spike? The queue grows faster than it drains, every request waits longer than its deadline, and the service is busy doing work that no user is still waiting for. Fast, clear refusals (a 429 or 503 with a retry-after time) are kinder than slow failures.

# E04. Spend guards and rate limits

**Scenario.** One customer's script got stuck in a loop and sent 40,000 requests overnight; the bill for that night was more than the whole previous month. You add two guards in front of the model: a **daily budget per tenant** that warns at 80% and blocks once spent, and a **token-bucket rate limiter** that allows short bursts but caps the steady rate.

Only the Python standard library is needed.

**Task.** In `solution.py`.

`SpendGuard(budgets, warn_at=0.8)`, where `budgets` is `{tenant: dollars per day}`:

- `check(tenant, estimated_cost, day)`: decide before a call. `"block"` if the tenant is unknown or if the day's spend plus the estimate would exceed the budget; otherwise `"warn"` if it would reach `warn_at` times the budget or more; otherwise `"allow"`. It records nothing.
- `record(tenant, cost, day)`: add the actual cost to that tenant's spend for `day` (a string such as `"2027-01-06"`). Each day starts from zero.
- `spent(tenant, day)`: the spend so far that day, rounded to 6 places.

`TokenBucket(rate, capacity)`: the bucket starts full with `capacity` tokens and refills at `rate` tokens per second, never above `capacity`.

- `take(now, n=1)`: refill for the time since the last call (the first call refills nothing), then, if at least `n` tokens are there, remove them and return `True`; otherwise return `False` and remove nothing. `now` never goes backwards.

**What if** you only had a monthly budget? The runaway script would spend the month's money in one night, and every other user of that tenant would be blocked for the rest of the month.

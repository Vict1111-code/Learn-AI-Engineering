# E02. A circuit breaker

**Scenario.** When the model provider is down, every request that calls it waits for an error or a timeout, and the calls pile onto a service that is trying to recover. A **circuit breaker** watches the results of calls to one dependency. After too many failures it **opens**: calls are refused at once, so the caller goes straight to its fallback. After a cool-down it lets **one probe** through (**half-open**). If the probe succeeds the breaker **closes** again; if it fails, it opens for another cool-down.

Only the Python standard library is needed. Time is passed in, so tests need no waiting.

**Task.** In `solution.py`, write `CircuitBreaker(window=10, failures_to_open=5, cool_down=10.0)`.

- `state`: `"closed"`, `"open"` or `"half_open"`; it starts `"closed"`.
- `allow(now)`: may a call go ahead at time `now`?
  - closed: `True`;
  - open: if at least `cool_down` seconds have passed since it opened, switch to half-open and treat it as half-open below; otherwise `False`;
  - half-open: `True` for the first call (the probe), `False` for any other call until the probe's result is recorded.
- `record(ok, now)`: the result of a call that was allowed.
  - half-open: a success closes the breaker and clears its history; a failure opens it again at `now`.
  - closed: remember the result, keeping only the last `window` results. If `failures_to_open` or more of them are failures, open the breaker at `now` and clear the history.
- `opened_at`: the time it last opened, or `None`.

**What if** the breaker let every request through as a probe while half-open? During a long outage it would send a burst of calls at every cool-down, exactly when the dependency can least take them. One probe is enough to learn whether it is back.

# E04. A job queue with retries and a dead-letter list

**Scenario.** Some AI work is too slow for a web request: re-embedding a tenant's documents, summarising a long call recording, running a nightly eval. The API puts a job on a queue and returns at once; workers take jobs, retry the ones that fail for a passing reason, and park the ones that keep failing so a person can look. You build that logic, without real time or threads, so it can be tested exactly.

Only the Python standard library is needed.

**Task.** In `solution.py`, write a class `JobQueue(max_attempts=3, base_delay=2)`.

- `submit(job_id, payload, now)`: add a job, ready at time `now`. Submitting an id that is already queued, running or done does nothing and returns `False`; otherwise (including a job in the dead-letter list, which a person may resubmit) it queues the job and returns `True`.
- `next_ready(now)`: the id of the job that has been ready longest among those ready at or before `now` (ties broken by submit order), marked as running; `None` if none is ready.
- `fail(job_id, now, retryable=True)`: record a failed attempt. If the error is retryable and the job has had fewer than `max_attempts` attempts, schedule it again at `now + base_delay * 2 ** (attempts - 1)` (2, then 4, then 8 seconds with the defaults). Otherwise move it to the dead-letter list.
- `succeed(job_id)`: mark it done.
- `state(job_id)`: one of `"queued"`, `"running"`, `"done"`, `"dead"`.
- `attempts(job_id)`: the number of failed attempts so far.
- `dead_letters()`: the ids in the dead-letter list, in the order they arrived there.

**What if** a worker crashed after doing the work but before calling `succeed`? The job would run again. That is why queues are usually "at least once", and why each job must be safe to repeat (exercise 1's idempotency applies here too).

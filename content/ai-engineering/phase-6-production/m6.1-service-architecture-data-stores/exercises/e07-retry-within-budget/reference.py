import random

RETRYABLE = {429, 500, 502, 503, 504}


def backoff(attempt, base=0.5, cap=8.0):
    """The longest wait after failed attempt number `attempt` (1, 2, 3, ...)."""
    return min(cap, base * 2 ** (attempt - 1))


def call_with_retries(call, max_retries, attempt_timeout, budget, clock, sleep,
                      base=0.5, cap=8.0, rand=random.random):
    start = clock()
    attempts = 0
    status, body = 504, {"error": "deadline exceeded"}
    while True:
        remaining = budget - (clock() - start)
        if remaining <= 0:
            break
        status, body = call(min(attempt_timeout, remaining))
        attempts += 1
        if status not in RETRYABLE or attempts > max_retries:
            break
        wait = rand() * backoff(attempts, base, cap)
        if status == 429 and isinstance(body, dict) and "retry_after" in body:
            wait = max(wait, float(body["retry_after"]))
        if clock() - start + wait >= budget:
            break
        sleep(wait)
    return {"status": status, "body": body, "attempts": attempts}

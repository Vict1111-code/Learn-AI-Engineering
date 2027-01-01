import random

RETRYABLE = {429, 500, 502, 503, 504}


def backoff(attempt, base=0.5, cap=8.0):
    raise NotImplementedError


def call_with_retries(call, max_retries, attempt_timeout, budget, clock, sleep,
                      base=0.5, cap=8.0, rand=random.random):
    """Try once, retry passing failures, and never go past the budget. See README."""
    status, body = call(attempt_timeout)
    return {"status": status, "body": body, "attempts": 1}

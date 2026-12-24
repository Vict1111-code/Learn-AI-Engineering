import random
import time


class APIError(Exception):
    def __init__(self, status, retry_after=None):
        super().__init__(f"status {status}")
        self.status, self.retry_after = status, retry_after


def should_retry(error):
    return error.status is None or error.status in (408, 409, 429) or error.status >= 500


def backoff_delay(attempt, base=0.5, cap=8.0, rand=random.random):
    d = min(cap, base * 2 ** attempt)
    return d * (0.5 + 0.5 * rand())


def call_with_retries(call, max_retries=2, base=0.5, cap=8.0, max_wait=30.0, sleep=time.sleep, rand=random.random):
    waited = 0.0
    for attempt in range(max_retries + 1):
        try:
            return call()
        except APIError as error:
            if not should_retry(error) or attempt == max_retries:
                raise
            wait = backoff_delay(attempt, base, cap, rand)
            if error.retry_after is not None:
                wait = max(wait, error.retry_after)
            if waited + wait > max_wait:
                raise
            sleep(wait)
            waited += wait

import random
import time


class APIError(Exception):
    def __init__(self, status, retry_after=None):
        super().__init__(f"status {status}")
        self.status, self.retry_after = status, retry_after


def should_retry(error):
    raise NotImplementedError


def backoff_delay(attempt, base=0.5, cap=8.0, rand=random.random):
    raise NotImplementedError


def call_with_retries(call, max_retries=2, base=0.5, cap=8.0, max_wait=30.0, sleep=time.sleep, rand=random.random):
    raise NotImplementedError

def backoff(attempt, base=0.1, cap=5.0):
    raise NotImplementedError


def jittered(attempt, rng, base=0.1, cap=5.0):
    raise NotImplementedError


class RetryBudget:
    def __init__(self, ratio=0.1, max_tokens=10.0, start=10.0):
        self.tokens = float(start)

    def on_request(self):
        pass

    def try_spend(self):
        return True


def call(fn, budget, sleep, rng, max_attempts=3, retryable=("timeout", "overloaded")):
    attempts = 0
    while True:
        attempts += 1
        status = fn()
        if status == "ok" or attempts >= max_attempts:
            return status, attempts

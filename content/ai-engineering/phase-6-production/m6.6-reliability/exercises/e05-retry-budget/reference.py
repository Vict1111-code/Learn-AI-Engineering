def backoff(attempt, base=0.1, cap=5.0):
    return min(cap, base * 2 ** attempt)


def jittered(attempt, rng, base=0.1, cap=5.0):
    return round(rng.uniform(0, backoff(attempt, base, cap)), 4)


class RetryBudget:
    def __init__(self, ratio=0.1, max_tokens=10.0, start=10.0):
        self.ratio, self.max_tokens, self.tokens = ratio, max_tokens, float(start)

    def on_request(self):
        self.tokens = min(self.max_tokens, self.tokens + self.ratio)

    def try_spend(self):
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


def call(fn, budget, sleep, rng, max_attempts=3, retryable=("timeout", "overloaded")):
    budget.on_request()
    attempts = 0
    while True:
        attempts += 1
        status = fn()
        if status == "ok" or status not in retryable:
            return status, attempts
        if attempts >= max_attempts or not budget.try_spend():
            return status, attempts
        sleep(jittered(attempts - 1, rng))

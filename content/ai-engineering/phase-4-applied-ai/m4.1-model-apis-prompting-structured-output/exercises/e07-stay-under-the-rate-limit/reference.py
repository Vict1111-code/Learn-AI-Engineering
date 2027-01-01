class RateLimiter:
    def __init__(self, requests_per_minute, tokens_per_minute, clock):
        self.limits = {"requests": float(requests_per_minute), "tokens": float(tokens_per_minute)}
        self.level = dict(self.limits)
        self.clock = clock
        self.last = clock()

    def _refill(self):
        now = self.clock()
        passed = max(0.0, now - self.last)
        self.last = now
        for k, limit in self.limits.items():
            self.level[k] = min(limit, self.level[k] + passed * limit / 60)

    def wait_time(self, tokens):
        if tokens < 1 or tokens > self.limits["tokens"]:
            raise ValueError(f"a call of {tokens} tokens can never fit a budget of {self.limits['tokens']:.0f}")
        self._refill()
        waits = [0.0]
        for k, need in (("requests", 1), ("tokens", tokens)):
            missing = need - self.level[k]
            if missing > 1e-9:
                waits.append(missing / (self.limits[k] / 60))
        return max(waits)

    def try_acquire(self, tokens):
        if self.wait_time(tokens) > 0:
            return False
        self.level["requests"] -= 1
        self.level["tokens"] -= tokens
        return True

    def run(self, call, tokens, sleep):
        while not self.try_acquire(tokens):
            sleep(self.wait_time(tokens))
        return call()

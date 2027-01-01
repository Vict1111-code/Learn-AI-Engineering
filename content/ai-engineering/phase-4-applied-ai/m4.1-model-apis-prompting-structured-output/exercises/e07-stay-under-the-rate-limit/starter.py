class RateLimiter:
    def __init__(self, requests_per_minute, tokens_per_minute, clock):
        self.clock = clock

    def wait_time(self, tokens):
        return 0.0

    def try_acquire(self, tokens):
        return True

    def run(self, call, tokens, sleep):
        return call()

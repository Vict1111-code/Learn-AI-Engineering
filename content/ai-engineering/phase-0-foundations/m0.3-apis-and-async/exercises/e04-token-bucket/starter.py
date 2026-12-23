import time


class TokenBucket:
    def __init__(self, capacity: float, refill_per_sec: float, clock=time.monotonic):
        raise NotImplementedError

    def try_acquire(self, n: float = 1) -> bool:
        raise NotImplementedError

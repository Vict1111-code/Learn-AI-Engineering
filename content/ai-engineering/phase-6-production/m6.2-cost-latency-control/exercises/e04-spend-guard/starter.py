class SpendGuard:
    def __init__(self, budgets, warn_at=0.8):
        raise NotImplementedError

    def check(self, tenant, estimated_cost, day):
        raise NotImplementedError

    def record(self, tenant, cost, day):
        raise NotImplementedError

    def spent(self, tenant, day):
        raise NotImplementedError


class TokenBucket:
    def __init__(self, rate, capacity):
        raise NotImplementedError

    def take(self, now, n=1):
        raise NotImplementedError

class SpendGuard:
    def __init__(self, budgets, warn_at=0.8):
        self.budgets = dict(budgets)
        self.warn_at = warn_at
        self._spent = {}

    def check(self, tenant, estimated_cost, day):
        if tenant not in self.budgets:
            return "block"
        budget = self.budgets[tenant]
        after = self._spent.get((tenant, day), 0.0) + estimated_cost
        if after > budget:
            return "block"
        if after >= self.warn_at * budget:
            return "warn"
        return "allow"

    def record(self, tenant, cost, day):
        self._spent[(tenant, day)] = self._spent.get((tenant, day), 0.0) + cost

    def spent(self, tenant, day):
        return round(self._spent.get((tenant, day), 0.0), 6)


class TokenBucket:
    def __init__(self, rate, capacity):
        self.rate, self.capacity = rate, capacity
        self.tokens = float(capacity)
        self.last = None

    def take(self, now, n=1):
        if self.last is not None:
            self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False

class Shedder:
    def __init__(self, rate, burst, reserve=0.2):
        self.rate, self.burst, self.reserve = rate, burst, reserve
        self._tokens, self._last = float(burst), None
        self.stats = {p: [0, 0] for p in ("critical", "normal", "background")}

    def _refill(self, now):
        if self._last is not None:
            self._tokens = min(self.burst, self._tokens + (now - self._last) * self.rate)
        self._last = now

    def tokens(self, now):
        self._refill(now)
        return round(self._tokens, 3)

    def admit(self, priority, now):
        self._refill(now)
        floor = {"critical": 0.0, "normal": self.reserve * self.burst, "background": self.burst / 2}[priority]
        ok = self._tokens >= 1 and self._tokens - 1 >= floor
        if ok:
            self._tokens -= 1
        self.stats[priority][0 if ok else 1] += 1
        return ok

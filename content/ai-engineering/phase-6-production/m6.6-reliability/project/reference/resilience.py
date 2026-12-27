"""One good answer: a timeout on every call, a circuit breaker around the primary, then fallback, then cache."""
from sim import DEADLINE

PRIMARY_TIMEOUT = 4.0      # p99 of normal primary latency is about 3.4 s
FALLBACK_TIMEOUT = 3.0
WINDOW = 10                # breaker looks at the last 10 primary calls
OPEN_AFTER = 5             # ... and opens when 5 of them failed
COOL_DOWN = 10.0           # seconds open before one probe is allowed


class CircuitBreaker:
    def __init__(self):
        self.state, self.results, self.opened_at, self.probing = "closed", [], 0.0, False

    def allow(self, now):
        if self.state == "open" and now - self.opened_at >= COOL_DOWN:
            self.state, self.probing = "half_open", False
        if self.state == "closed":
            return True
        if self.state == "half_open" and not self.probing:
            self.probing = True
            return True
        return False

    def record(self, ok, now):
        if self.state == "half_open":
            if ok:
                self.state, self.results = "closed", []
            else:
                self.state, self.opened_at = "open", now
            self.probing = False
            return
        self.results = (self.results + [ok])[-WINDOW:]
        if self.results.count(False) >= OPEN_AFTER:
            self.state, self.opened_at, self.results = "open", now, []


class Policy:
    def __init__(self):
        self.breaker = CircuitBreaker()

    def handle(self, req, now, call):
        spent = 0.0
        if self.breaker.allow(now):
            r = call("primary", PRIMARY_TIMEOUT)
            spent += r["latency"]
            self.breaker.record(r["ok"], r["time"])
            if r["ok"]:
                return
        r = call("fallback", min(FALLBACK_TIMEOUT, DEADLINE - spent - 0.1))
        spent += r["latency"]
        if r["ok"]:
            return
        if req["faq"]:
            call("cache", 0.5)

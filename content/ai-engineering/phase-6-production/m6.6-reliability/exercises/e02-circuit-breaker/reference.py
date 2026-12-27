class CircuitBreaker:
    def __init__(self, window=10, failures_to_open=5, cool_down=10.0):
        self.window, self.failures_to_open, self.cool_down = window, failures_to_open, cool_down
        self.state, self.opened_at, self._history, self._probe_out = "closed", None, [], False

    def allow(self, now):
        if self.state == "open" and now - self.opened_at >= self.cool_down:
            self.state, self._probe_out = "half_open", False
        if self.state == "closed":
            return True
        if self.state == "half_open" and not self._probe_out:
            self._probe_out = True
            return True
        return False

    def record(self, ok, now):
        if self.state == "half_open":
            if ok:
                self.state, self._history = "closed", []
            else:
                self.state, self.opened_at = "open", now
            self._probe_out = False
            return
        self._history = (self._history + [ok])[-self.window:]
        if self._history.count(False) >= self.failures_to_open:
            self.state, self.opened_at, self._history = "open", now, []

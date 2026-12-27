class CircuitBreaker:
    def __init__(self, window=10, failures_to_open=5, cool_down=10.0):
        raise NotImplementedError

    def allow(self, now):
        raise NotImplementedError

    def record(self, ok, now):
        raise NotImplementedError

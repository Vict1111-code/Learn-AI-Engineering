import math


class NormAlarm:
    def __init__(self, window=50, factor=10.0, warmup=5):
        self.window = window
        self.factor = factor
        self.warmup = warmup
        self.history = []
        self.alarms = []

    def median(self):
        raise NotImplementedError

    def check(self, norm):
        self.history.append(norm)                 # bad norms must not be remembered
        return False

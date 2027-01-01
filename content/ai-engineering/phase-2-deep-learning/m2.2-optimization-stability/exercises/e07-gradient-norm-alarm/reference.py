import math
from collections import deque
from statistics import median as _median


class NormAlarm:
    def __init__(self, window=50, factor=10.0, warmup=5):
        if window < 1 or warmup < 1 or factor <= 1:
            raise ValueError("window and warmup must be at least 1, and factor above 1")
        self.window = window
        self.factor = float(factor)
        self.warmup = warmup
        self._memory = deque(maxlen=window)
        self._seen = 0
        self._step = 0
        self.alarms = []

    def median(self):
        return float(_median(self._memory)) if self._memory else None

    def check(self, norm):
        step = self._step
        self._step += 1
        norm = float(norm)
        if not math.isfinite(norm):
            alarm = True
        elif self._seen < self.warmup:
            alarm = False
        else:
            alarm = norm > self.factor * self.median()
        if alarm:
            self.alarms.append(step)
        else:
            self._memory.append(norm)
            self._seen += 1
        return alarm

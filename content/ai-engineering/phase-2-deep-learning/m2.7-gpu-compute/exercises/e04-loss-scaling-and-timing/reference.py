import numpy as np


class LossScaler:
    def __init__(self, scale=65536.0, growth_every=2000):
        self.scale, self.growth_every, self._good = scale, growth_every, 0

    def scale_loss(self, loss):
        return loss * self.scale

    def unscale(self, grads):
        new = [g.astype(np.float32) / np.float32(self.scale) for g in grads]
        return all(bool(np.isfinite(g).all()) for g in new), new

    def update(self, ok):
        if not ok:
            self.scale, self._good = self.scale / 2, 0
            return
        self._good += 1
        if self._good == self.growth_every:
            self.scale, self._good = self.scale * 2, 0


def time_step(step, clock, sync, warmup=3, repeats=5):
    for _ in range(warmup):
        step()
    times = []
    for _ in range(repeats):
        sync()
        start = clock()
        step()
        sync()
        times.append(clock() - start)
    return float(np.median(times))


def speedup(share, factor):
    return 1 / ((1 - share) + share / factor)


def run_cost(examples, epochs, examples_per_second, price_per_hour):
    return examples * epochs / examples_per_second / 3600 * price_per_hour

import numpy as np


class LossScaler:
    def __init__(self, scale=65536.0, growth_every=2000):
        raise NotImplementedError

    def scale_loss(self, loss):
        raise NotImplementedError

    def unscale(self, grads):
        raise NotImplementedError

    def update(self, ok):
        raise NotImplementedError


def time_step(step, clock, sync, warmup=3, repeats=5):
    raise NotImplementedError


def speedup(share, factor):
    raise NotImplementedError


def run_cost(examples, epochs, examples_per_second, price_per_hour):
    raise NotImplementedError

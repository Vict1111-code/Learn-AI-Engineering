import numpy as np
import pytest
from solution import LossScaler, run_cost, speedup, time_step


def test_small_gradients_survive():
    s, true = LossScaler(), np.array([1e-9, 2e-8, 1e-3])
    assert (true.astype(np.float16) == 0)[0]                          # lost without scaling
    ok, (g,) = s.unscale([(true * s.scale_loss(1.0)).astype(np.float16)])
    assert ok is True and g.dtype == np.float32
    assert g == pytest.approx(true, rel=1e-2)


def test_divide_after_converting():
    s = LossScaler(scale=1024.0)
    ok, (g,) = s.unscale([np.array([6e-8 * 1024], dtype=np.float16)])
    assert g[0] == pytest.approx(6e-8, rel=0.02)


def test_overflow_is_found_in_any_array():
    s = LossScaler()
    assert s.unscale([np.ones(2, np.float16), np.array([1.0, np.inf], np.float16)])[0] is False
    assert s.unscale([np.array([np.nan], np.float16)])[0] is False


def test_the_scale_follows_the_results():
    s = LossScaler(scale=8.0, growth_every=3)
    history = []
    for ok in (True, True, False, True, True, True, True, True, True):
        s.update(ok)
        history.append(s.scale)
    assert history == [8, 8, 4, 4, 4, 8, 8, 8, 16]


class Gpu:
    """A pretend GPU: step() returns at once, and the work is only finished after sync()."""

    def __init__(self, costs):
        self.now, self.queue, self.costs, self.calls = 0.0, 0.0, list(costs), 0

    def step(self):
        self.now += 0.001
        self.queue += self.costs[min(self.calls, len(self.costs) - 1)]
        self.calls += 1

    def sync(self):
        self.now += self.queue
        self.queue = 0.0

    def clock(self):
        return self.now


def test_time_step_waits_for_the_gpu():
    gpu = Gpu([1.0])
    assert time_step(gpu.step, gpu.clock, gpu.sync) == pytest.approx(1.001) and gpu.calls == 8


def test_the_slow_start_does_not_count():
    gpu = Gpu([30.0, 9.0, 1.0])
    assert time_step(gpu.step, gpu.clock, gpu.sync, warmup=2) == pytest.approx(1.001)


def test_one_slow_step_does_not_count():
    gpu = Gpu([1.0, 1.0, 50.0, 1.0])
    assert time_step(gpu.step, gpu.clock, gpu.sync, warmup=0) == pytest.approx(1.001)


def test_warmup_work_is_not_charged_to_the_first_reading():
    gpu = Gpu([100.0, 1.0])
    assert time_step(gpu.step, gpu.clock, gpu.sync, warmup=1, repeats=1) == pytest.approx(1.001)


def test_speedup():
    assert speedup(1.0, 4) == pytest.approx(4) and speedup(0.0, 100) == pytest.approx(1)
    assert speedup(0.4, 1e12) == pytest.approx(1 / 0.6)


def test_run_cost():
    assert run_cost(1_000_000, 3, 500, 2.40) == pytest.approx(4.0)

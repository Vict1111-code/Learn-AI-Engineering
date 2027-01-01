import math

import pytest
from solution import NormAlarm


def normal_norms(n):
    return [0.30 + 0.01 * (i % 5) for i in range(n)]      # 0.30 .. 0.34


def test_quiet_on_normal_training():
    a = NormAlarm()
    assert not any(a.check(x) for x in normal_norms(200))
    assert a.alarms == []
    assert a.median() == pytest.approx(0.32)


def test_catches_the_bad_batch_and_keeps_it_out():
    a = NormAlarm(window=20)
    norms = normal_norms(40)
    norms[30] = 45.0
    flags = [a.check(x) for x in norms]
    assert a.alarms == [30] and flags[30] is True
    assert a.median() < 0.35


def test_burst_of_bad_batches_all_flagged():
    a = NormAlarm(window=10)
    for x in normal_norms(10):
        a.check(x)
    flags = [a.check(5.0) for _ in range(30)]
    assert all(flags)
    assert a.alarms == list(range(10, 40))


def test_warmup_and_non_finite():
    a = NormAlarm(warmup=3)
    assert a.median() is None
    assert a.check(math.nan) is True            # even before warm-up
    assert a.check(100.0) is False              # no "normal" yet
    assert a.check(1.0) is False
    assert a.check(math.inf) is True
    assert a.check(1.0) is False                # third normal norm: warm-up over
    assert a.check(50.0) is True                # 50 > 10 * median(100, 1, 1)
    assert a.alarms == [0, 3, 5]


def test_window_forgets_old_norms():
    a = NormAlarm(window=5, factor=3.0, warmup=1)
    for x in [10.0] * 5 + [1.0] * 5:
        a.check(x)
    assert a.median() == pytest.approx(1.0)
    assert a.check(4.0) is True


def test_bad_settings():
    for kwargs in ({"window": 0}, {"warmup": 0}, {"factor": 1.0}):
        with pytest.raises(ValueError):
            NormAlarm(**kwargs)

import pytest
from solution import RateLimiter


class FakeTime:
    def __init__(self):
        self.now = 0.0
        self.sleeps = []

    def clock(self):
        return self.now

    def sleep(self, s):
        assert s > 0
        self.sleeps.append(s)
        self.now += s


def test_starts_full_and_takes_from_both_buckets():
    t = FakeTime()
    lim = RateLimiter(60, 6000, t.clock)            # refills 1 request and 100 tokens per second
    assert lim.wait_time(6000) == 0.0
    assert lim.try_acquire(5000) is True
    assert lim.try_acquire(2000) is False           # only 1000 tokens left
    assert lim.wait_time(2000) == pytest.approx(10.0)
    t.now = 10.0
    assert lim.try_acquire(2000) is True


def test_the_request_bucket_limits_too():
    t = FakeTime()
    lim = RateLimiter(2, 100_000, t.clock)          # one request every 30 seconds
    assert lim.try_acquire(10) and lim.try_acquire(10)
    assert lim.try_acquire(10) is False
    assert lim.wait_time(10) == pytest.approx(30.0)


def test_refill_never_goes_above_the_limit():
    t = FakeTime()
    lim = RateLimiter(60, 6000, t.clock)
    t.now = 3600.0
    assert lim.try_acquire(6000) is True
    assert lim.wait_time(6000) == pytest.approx(60.0)


def test_calls_that_can_never_fit():
    lim = RateLimiter(60, 6000, FakeTime().clock)
    with pytest.raises(ValueError):
        lim.wait_time(6001)
    with pytest.raises(ValueError):
        lim.try_acquire(0)


def test_run_spreads_a_batch_evenly():
    t = FakeTime()
    lim = RateLimiter(60, 20_000, t.clock)
    done = []
    for i in range(5):
        done.append(lim.run(lambda i=i: (i, t.now), 8_000, t.sleep))
    assert [d[0] for d in done] == [0, 1, 2, 3, 4]
    starts = [d[1] for d in done]
    assert starts[0] == 0.0 and starts[1] == 0.0          # 16,000 of the 20,000 fit at once
    assert starts[2] == pytest.approx(12.0)               # 4,000 left, 4,000 more needed at 333.3 per second
    assert starts[3] == pytest.approx(36.0) and starts[4] == pytest.approx(60.0)
    assert all(s > 0 for s in t.sleeps)


def test_run_does_not_sleep_when_allowed():
    t = FakeTime()
    lim = RateLimiter(60, 6000, t.clock)
    assert lim.run(lambda: "ok", 100, t.sleep) == "ok"
    assert t.sleeps == []

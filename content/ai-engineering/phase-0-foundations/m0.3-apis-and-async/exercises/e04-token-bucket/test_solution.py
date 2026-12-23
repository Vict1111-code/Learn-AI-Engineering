from solution import TokenBucket


class FakeClock:
    def __init__(self): self.t = 100.0
    def __call__(self): return self.t


def test_starts_full_and_drains():
    c = FakeClock(); b = TokenBucket(3, 1, clock=c)
    assert [b.try_acquire() for _ in range(4)] == [True, True, True, False]


def test_refills_over_time():
    c = FakeClock(); b = TokenBucket(2, 1, clock=c)
    b.try_acquire(2)
    assert not b.try_acquire()
    c.t += 1.0
    assert b.try_acquire()
    assert not b.try_acquire()


def test_never_exceeds_capacity():
    c = FakeClock(); b = TokenBucket(2, 10, clock=c)
    c.t += 100
    assert b.try_acquire(2)
    assert not b.try_acquire()


def test_failed_acquire_takes_nothing():
    c = FakeClock(); b = TokenBucket(2, 1, clock=c)
    assert not b.try_acquire(3)
    assert b.try_acquire(2)


def test_clock_going_backwards_is_safe():
    c = FakeClock(); b = TokenBucket(2, 1, clock=c)
    b.try_acquire(2)
    c.t -= 50
    assert not b.try_acquire()

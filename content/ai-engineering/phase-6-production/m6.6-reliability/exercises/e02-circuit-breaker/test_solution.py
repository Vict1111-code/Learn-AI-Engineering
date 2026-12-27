from solution import CircuitBreaker


def test_opens_after_enough_failures():
    b = CircuitBreaker(window=10, failures_to_open=5, cool_down=10.0)
    assert b.state == "closed" and b.opened_at is None
    for i, ok in enumerate([True, False, True, False, False, True, False]):
        assert b.allow(i)
        b.record(ok, i)
    assert b.state == "closed"                     # 4 failures in the window
    b.record(False, 7.5)
    assert b.state == "open" and b.opened_at == 7.5
    assert not b.allow(8) and not b.allow(17.4)


def test_old_failures_leave_the_window():
    b = CircuitBreaker(window=4, failures_to_open=3, cool_down=5)
    for i, ok in enumerate([False, False, True, True, True, False]):
        b.record(ok, i)
    assert b.state == "closed"                     # last 4: True, True, True, False


def test_half_open_lets_one_probe():
    b = CircuitBreaker(window=3, failures_to_open=2, cool_down=10)
    b.record(False, 0); b.record(False, 1)
    assert b.state == "open"
    assert b.allow(11) and b.state == "half_open"
    assert not b.allow(11.5)                       # the probe is still out
    b.record(False, 12)
    assert b.state == "open" and b.opened_at == 12
    assert not b.allow(20)
    assert b.allow(22)
    b.record(True, 22.5)
    assert b.state == "closed" and b.allow(23)
    b.record(False, 24)
    assert b.state == "closed"                     # history was cleared when it closed

from solution import Shedder


def test_priorities_under_pressure():
    s = Shedder(rate=1, burst=10, reserve=0.2)
    assert s.tokens(0) == 10
    got = [s.admit("background", 0) for _ in range(8)]
    assert got == [True] * 5 + [False] * 3            # background keeps half the bucket free
    got = [s.admit("normal", 0) for _ in range(5)]
    assert got == [True] * 3 + [False] * 2            # normal leaves 2 tokens (20%) for critical
    assert s.admit("critical", 0) and s.admit("critical", 0)
    assert not s.admit("critical", 0)
    assert s.tokens(0) == 0
    assert s.stats == {"critical": [2, 1], "normal": [3, 2], "background": [5, 3]}


def test_refill():
    s = Shedder(rate=2, burst=4)
    for _ in range(4):
        assert s.admit("critical", 0)
    assert s.tokens(0.25) == 0.5
    assert not s.admit("critical", 0.25)
    assert s.admit("critical", 0.5)
    assert s.tokens(100) == 4                         # never above burst


def test_spike():
    s = Shedder(rate=10, burst=20)
    served = sum(s.admit("normal", i / 50) for i in range(500))      # 50 requests/s for 10 s
    assert 100 <= served <= 120
    assert s.stats["normal"][0] == served

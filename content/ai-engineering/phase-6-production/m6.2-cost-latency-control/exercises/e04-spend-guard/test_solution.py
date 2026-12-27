from solution import SpendGuard, TokenBucket


def test_spend_guard():
    g = SpendGuard({"kora": 10.0, "lumen": 2.0})
    assert g.check("kora", 1.0, "d1") == "allow"
    g.record("kora", 7.5, "d1")
    assert g.spent("kora", "d1") == 7.5
    assert g.check("kora", 0.4, "d1") == "allow"     # 7.9 < 8
    assert g.check("kora", 0.5, "d1") == "warn"      # exactly 8
    assert g.check("kora", 2.5, "d1") == "warn"      # exactly the budget
    assert g.check("kora", 2.6, "d1") == "block"
    assert g.check("kora", 2.6, "d2") == "allow"     # a new day
    assert g.check("nobody", 0.0, "d1") == "block"
    g.record("lumen", 0.1, "d1"); g.record("lumen", 0.2, "d1")
    assert g.spent("lumen", "d1") == 0.3
    assert g.spent("lumen", "d2") == 0.0


def test_warn_at_setting():
    g = SpendGuard({"t": 100.0}, warn_at=0.5)
    assert g.check("t", 49.0, "d") == "allow"
    assert g.check("t", 50.0, "d") == "warn"


def test_token_bucket():
    b = TokenBucket(rate=2, capacity=5)
    assert all(b.take(0) for _ in range(5))   # a burst of 5
    assert not b.take(0)
    assert not b.take(0.4)                     # 0.8 tokens
    assert b.take(0.5)                         # 1.0 token
    assert not b.take(0.5)
    assert b.take(10, n=5)                     # refilled, capped at 5
    assert not b.take(10)
    assert not b.take(11, n=3)                 # 2 tokens, nothing taken
    assert b.take(11, n=2)

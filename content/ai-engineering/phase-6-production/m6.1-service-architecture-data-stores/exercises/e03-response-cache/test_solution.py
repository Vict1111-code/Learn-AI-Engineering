from solution import ResponseCache, cache_key


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def test_key_normalises_and_separates():
    a = cache_key("kora", "m1", "v6", "How long do refunds take?")
    assert a == cache_key("kora", "m1", "v6", "  how long   do REFUNDS take ")
    assert a != cache_key("lumen", "m1", "v6", "How long do refunds take?")
    assert a != cache_key("kora", "m2", "v6", "How long do refunds take?")
    assert a != cache_key("kora", "m1", "v7", "How long do refunds take?")
    assert len(a) == 64


def test_ttl():
    clock = Clock()
    c = ResponseCache(10, 60, clock)
    c.put("k", "7 to 10 days")
    clock.t += 59
    assert c.get("k") == "7 to 10 days"
    clock.t += 2
    assert c.get("k") is None
    assert c.stats() == {"hits": 1, "misses": 1, "size": 0}


def test_lru_eviction():
    clock = Clock()
    c = ResponseCache(2, 600, clock)
    c.put("a", 1)
    c.put("b", 2)
    assert c.get("a") == 1          # a is now most recently used
    c.put("c", 3)                   # evicts b
    assert c.get("b") is None
    assert c.get("a") == 1 and c.get("c") == 3


def test_invalidate():
    clock = Clock()
    c = ResponseCache(10, 600, clock)
    c.put("r1", {"answer": "Refunds take 7 days", "sources": ["refund-policy"]})
    c.put("r2", {"answer": "Refunds take 7 days", "sources": ["refund-policy", "faq"]})
    c.put("d1", {"answer": "Lagos in 2 days", "sources": ["delivery"]})
    assert c.invalidate(lambda v: "refund-policy" in v["sources"]) == 2
    assert c.stats()["size"] == 1 and c.get("d1")["sources"] == ["delivery"]

from solution import scanners

LOG = [
    ("203.0.113.9", "/", 200), ("203.0.113.9", "/about", 200), ("203.0.113.9", "/contact", 200),
    ("198.51.100.7", "/admin", 404), ("198.51.100.7", "/backup", 404),
    ("198.51.100.7", "/.git", 404), ("198.51.100.7", "/login", 200),
    ("192.0.2.5", "/missing", 404),
]


def test_finds_the_scanner():
    assert scanners(LOG) == ["198.51.100.7"]


def test_a_busy_customer_is_not_a_scanner():
    # 203.0.113.9 made three requests, all 200: not a scanner.
    assert "203.0.113.9" not in scanners(LOG)


def test_threshold():
    assert scanners(LOG, threshold=1) == ["192.0.2.5", "198.51.100.7"]
    assert scanners(LOG, threshold=4) == []


def test_empty():
    assert scanners([]) == []

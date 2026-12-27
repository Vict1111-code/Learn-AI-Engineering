import math

from solution import allowed, cosine, leaked, search

DOCS = [
    {"id": "lumen-refund", "tenant": "lumen", "vector": [1.0, 0.0, 0.0], "visibility": "public", "updated": "2026-11-02"},
    {"id": "lumen-refund-old", "tenant": "lumen", "vector": [0.99, 0.1, 0.0], "visibility": "public", "updated": "2025-01-10"},
    {"id": "lumen-staff", "tenant": "lumen", "vector": [0.98, 0.0, 0.2], "visibility": "staff", "updated": "2026-10-01"},
    {"id": "kora-refund", "tenant": "kora", "vector": [0.9, 0.3, 0.0], "visibility": "public", "updated": "2026-12-01"},
    {"id": "kora-staff", "tenant": "kora", "vector": [0.95, 0.0, 0.1], "visibility": "staff", "updated": "2026-12-05"},
    {"id": "kora-delivery", "tenant": "kora", "vector": [0.1, 1.0, 0.0], "visibility": "public", "updated": "2026-09-01"},
    {"id": "kora-warranty", "tenant": "kora", "vector": [0.0, 0.2, 1.0], "visibility": "public", "updated": "2026-08-01"},
]
Q = [1.0, 0.0, 0.0]


def test_cosine():
    assert math.isclose(cosine([1, 0], [1, 0]), 1.0)
    assert math.isclose(cosine([1, 0], [0, 1]), 0.0)
    assert cosine([], [1]) == 0.0
    assert cosine([0, 0], [1, 1]) == 0.0


def test_allowed():
    assert allowed(DOCS[3], "kora", False)
    assert not allowed(DOCS[4], "kora", False)
    assert allowed(DOCS[4], "kora", True)
    assert not allowed(DOCS[0], "kora", True)


def test_search_stays_in_tenant_and_fills_k():
    got = search(DOCS, Q, "kora", k=3)
    assert [i for i, _ in got] == ["kora-refund", "kora-delivery", "kora-warranty"]
    assert got[0] == ("kora-refund", 0.949)
    assert leaked(got, DOCS, "kora") == []


def test_staff_and_filters():
    assert [i for i, _ in search(DOCS, Q, "kora", is_staff=True, k=2)] == ["kora-staff", "kora-refund"]
    assert [i for i, _ in search(DOCS, Q, "kora", min_score=0.5)] == ["kora-refund"]
    assert [i for i, _ in search(DOCS, Q, "lumen", since="2026-01-01")] == ["lumen-refund"]


def test_leaked_spots_cross_tenant_results():
    naive = [("lumen-refund", 1.0), ("kora-refund", 0.949)]
    assert leaked(naive, DOCS, "kora") == ["lumen-refund"]

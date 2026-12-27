import math
import random

import pytest
from solution import Index, cosine, normalize


def test_normalize():
    v = normalize([3.0, 4.0])
    assert v == pytest.approx([0.6, 0.8])
    assert math.isclose(sum(x * x for x in normalize([1.0, 2.0, 2.0])), 1.0)
    with pytest.raises(ValueError):
        normalize([0.0, 0.0, 0.0])


def test_cosine():
    assert cosine([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)
    assert cosine([1, 0], [-1, 0]) == pytest.approx(-1.0)
    assert cosine([0.9, 0.1, 0.3], [0.8, 0.2, 0.4]) == pytest.approx(0.98364, abs=1e-4)
    with pytest.raises(ValueError):
        cosine([1, 2], [1, 2, 3])


def small_index():
    idx = Index()
    idx.add("missing-parcel", [0.9, 0.1, 0.3], "m1")
    idx.add("late-delivery", [0.8, 0.2, 0.4], "m1")
    idx.add("cake-recipe", [0.1, 0.9, 0.0], "m1")
    return idx


def test_search_order_and_scores():
    res = small_index().search([1.0, 0.1, 0.35], 2)
    assert [d for d, _ in res] == ["missing-parcel", "late-delivery"]
    assert res[0][1] == pytest.approx(cosine([1.0, 0.1, 0.35], [0.9, 0.1, 0.3]))
    assert len(small_index().search([1, 1, 1], 10)) == 3


def test_long_vectors_do_not_win():
    idx = small_index()
    idx.add("long-article", [x * 50 for x in [0.5, 0.6, 0.6]], "m1")     # long, but pointing elsewhere
    assert idx.search([0.9, 0.1, 0.3], 1)[0][0] == "missing-parcel"


def test_ties_are_ordered_by_id():
    idx = Index()
    for d in ["c", "a", "b"]:
        idx.add(d, [1.0, 1.0], "m1")
    assert [d for d, _ in idx.search([2.0, 2.0], 3)] == ["a", "b", "c"]


def test_one_model_per_index():
    idx = small_index()
    with pytest.raises(ValueError):
        idx.add("x", [0.1, 0.2, 0.3], "m2")
    with pytest.raises(ValueError):
        idx.add("x", [0.1, 0.2], "m1")


def test_replacing_a_document():
    idx = small_index()
    idx.add("cake-recipe", [0.9, 0.1, 0.31], "m1")
    assert len(idx) == 3
    assert idx.search([0.0, 1.0, 0.0], 1)[0][0] != "cake-recipe"


def test_duplicates():
    idx = small_index()
    idx.add("missing-parcel-copy", [0.91, 0.1, 0.29], "m1")
    pairs = idx.duplicates(0.99)
    assert pairs == [("missing-parcel", "missing-parcel-copy")]
    assert ("late-delivery", "missing-parcel") in idx.duplicates(0.98)
    assert all(a < b for a, b in idx.duplicates(-1.0)) and len(idx.duplicates(-1.0)) == 6


def test_many_random_vectors_match_brute_force():
    rng = random.Random(7)
    idx = Index()
    docs = {f"d{i:03d}": [rng.gauss(0, 1) for _ in range(16)] for i in range(200)}
    for d, v in docs.items():
        idx.add(d, v, "m1")
    q = [rng.gauss(0, 1) for _ in range(16)]
    want = sorted(docs, key=lambda d: -cosine(q, docs[d]))[:5]
    assert [d for d, _ in idx.search(q, 5)] == want

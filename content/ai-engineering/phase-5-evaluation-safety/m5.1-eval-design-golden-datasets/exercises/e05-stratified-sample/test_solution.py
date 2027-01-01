import pytest
from solution import allocate, slice_counts, stratified_sample

POOL = {"delivery": 600, "refund": 300, "account": 80, "pidgin": 20}


def make_cases():
    cases = []
    for topic, n in POOL.items():
        cases += [{"id": f"{topic}-{i}", "topic": topic} for i in range(n)]
    return cases


def test_slice_counts():
    cases = make_cases() + [{"id": "x"}]
    counts = slice_counts(cases, "topic")
    assert counts["delivery"] == 600 and counts["pidgin"] == 20
    assert counts[None] == 1


def test_allocate_minimum_then_proportion():
    q = allocate(POOL, 100, minimum=10)
    assert q == {"account": 14, "delivery": 47, "pidgin": 11, "refund": 28}
    assert sum(q.values()) == 100


def test_allocate_without_minimum_is_proportional():
    q = allocate(POOL, 100, minimum=0)
    assert q == {"account": 8, "delivery": 60, "pidgin": 2, "refund": 30}


def test_allocate_small_slice_and_ties():
    assert allocate({"a": 2, "b": 50}, 10, minimum=5) == {"a": 2, "b": 8}
    assert allocate({"b": 1, "a": 1}, 1, minimum=0) == {"a": 1, "b": 0}
    assert allocate({"a": 3, "b": 3}, 6) == {"a": 3, "b": 3}


def test_allocate_errors():
    with pytest.raises(ValueError):
        allocate(POOL, 2000)
    with pytest.raises(ValueError):
        allocate(POOL, 30, minimum=10)


def test_stratified_sample_meets_quotas_and_keeps_order():
    cases = make_cases()
    picked = stratified_sample(cases, "topic", 100, minimum=10, seed=7)
    assert len(picked) == 100
    assert slice_counts(picked, "topic") == {"delivery": 47, "refund": 28, "account": 14, "pidgin": 11}
    positions = [cases.index(c) for c in picked]
    assert positions == sorted(positions)
    assert len({c["id"] for c in picked}) == 100


def test_stratified_sample_is_repeatable():
    cases = make_cases()
    a = stratified_sample(cases, "topic", 40, minimum=5, seed=3)
    b = stratified_sample(cases, "topic", 40, minimum=5, seed=3)
    assert a == b

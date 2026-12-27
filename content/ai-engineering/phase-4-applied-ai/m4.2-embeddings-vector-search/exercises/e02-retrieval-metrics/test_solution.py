import math

import pytest
from solution import evaluate, ndcg_at_k, precision_at_k, recall_at_k, reciprocal_rank

RUN = ["d7", "d3", "d9", "d1", "d4"]
REL = {"d3": 1, "d4": 1, "d8": 1}


def test_lesson_example():
    assert recall_at_k(RUN, REL, 5) == pytest.approx(2 / 3)
    assert precision_at_k(RUN, REL, 5) == pytest.approx(0.4)
    assert reciprocal_rank(RUN, REL) == 0.5
    assert ndcg_at_k(RUN, REL, 5) == pytest.approx(0.4776, abs=1e-3)


def test_cutoff_matters():
    assert recall_at_k(RUN, REL, 2) == pytest.approx(1 / 3)
    assert precision_at_k(RUN, REL, 1) == 0.0
    assert recall_at_k(RUN, REL, 50) == pytest.approx(2 / 3)


def test_precision_divides_by_k():
    assert precision_at_k(["d3"], REL, 5) == pytest.approx(0.2)
    assert precision_at_k([], REL, 5) == 0.0


def test_no_relevant_documents_is_an_error():
    with pytest.raises(ValueError):
        recall_at_k(RUN, {}, 5)


def test_reciprocal_rank_not_found():
    assert reciprocal_rank(["a", "b"], REL) == 0.0
    assert reciprocal_rank(["d8"], REL) == 1.0


def test_graded_ndcg():
    rel = {"a": 3, "b": 1}
    assert ndcg_at_k(["a", "b"], rel, 5) == pytest.approx(1.0)
    worse = ndcg_at_k(["b", "a"], rel, 5)
    want = ((2 ** 1 - 1) / 1 + (2 ** 3 - 1) / math.log2(3)) / ((2 ** 3 - 1) / 1 + (2 ** 1 - 1) / math.log2(3))
    assert worse == pytest.approx(want)
    assert 0 < worse < 1


def test_duplicates_count_once():
    assert precision_at_k(["d3", "d3", "d3"], REL, 3) == pytest.approx(1 / 3)
    assert ndcg_at_k(["d3", "d3"], {"d3": 1}, 2) == pytest.approx(1.0)


def test_evaluate():
    golden = {"q1": REL, "q2": {"x": 1}, "q3": {"y": 2}}
    runs = {"q1": RUN, "q2": ["x", "z"]}                 # q3 has no run at all
    rep = evaluate(runs, golden, 5)
    assert rep["recall"] == pytest.approx((2 / 3 + 1 + 0) / 3)
    assert rep["precision"] == pytest.approx((0.4 + 0.2 + 0) / 3)
    assert rep["mrr"] == pytest.approx((0.5 + 1 + 0) / 3)
    assert rep["failed"] == ["q3"]
    assert 0 < rep["ndcg"] < 1

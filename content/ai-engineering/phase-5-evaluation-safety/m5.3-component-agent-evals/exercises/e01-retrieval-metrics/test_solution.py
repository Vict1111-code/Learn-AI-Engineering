import math

from solution import evaluate, ndcg_at_k, precision_at_k, recall_at_k, reciprocal_rank

RUNS = [
    {"retrieved": ["c4", "c1", "c9", "c2", "c7"], "relevant": ["c1", "c2"]},
    {"retrieved": ["c3", "c5", "c8", "c6", "c0"], "relevant": ["c3"]},
    {"retrieved": ["c2", "c6", "c4", "c5", "c1"], "relevant": ["c7", "c8"]},
]


def test_recall():
    assert recall_at_k(["a", "b", "c"], {"b", "z"}, 2) == 0.5
    assert recall_at_k(["a", "b", "c"], {"b", "z"}, 1) == 0.0
    assert recall_at_k(["a"], set(), 3) == 0.0


def test_precision_divides_by_k():
    assert precision_at_k(["a", "b", "c"], {"a", "c"}, 3) == 2 / 3
    assert precision_at_k(["a"], {"a"}, 5) == 0.2


def test_reciprocal_rank():
    assert reciprocal_rank(["x", "y", "a"], {"a"}) == 1 / 3
    assert reciprocal_rank(["x", "y"], {"a"}) == 0.0


def test_ndcg():
    assert ndcg_at_k(["a", "b"], {"a", "b"}, 2) == 1.0
    assert math.isclose(ndcg_at_k(["x", "a"], {"a"}, 2), 1 / math.log2(3))
    # one relevant id at rank 2 out of two relevant: (1/log2 3) / (1 + 1/log2 3)
    assert math.isclose(ndcg_at_k(["x", "a", "y"], {"a", "b"}, 3), (1 / math.log2(3)) / (1 + 1 / math.log2(3)))
    assert ndcg_at_k(["a"], set(), 3) == 0.0


def test_evaluate():
    assert evaluate(RUNS, 3) == {"recall": 0.5, "precision": 0.222, "mrr": 0.5, "ndcg": 0.462}
    assert evaluate(RUNS, 5) == {"recall": 0.667, "precision": 0.2, "mrr": 0.5, "ndcg": 0.55}

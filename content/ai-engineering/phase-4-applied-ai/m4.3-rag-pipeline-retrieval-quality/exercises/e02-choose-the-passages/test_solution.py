import pytest
from solution import mmr_select, rerank, select_passages

CANDS = [
    {"id": "refund-v1", "text": "refund bank card days old", "tokens": 300},
    {"id": "refund-v2", "text": "refund bank card days new", "tokens": 300},
    {"id": "bank-times", "text": "bank transfer times days", "tokens": 200},
    {"id": "wallets", "text": "wallet refund instant", "tokens": 150},
    {"id": "riders", "text": "rider delivery hours", "tokens": 100},
]
SCORES = {"refund-v2": 0.92, "refund-v1": 0.90, "bank-times": 0.70, "wallets": 0.55, "riders": 0.10}


def scorer(query, text):
    scorer.calls += 1
    return next(SCORES[c["id"]] for c in CANDS if c["text"] == text)


scorer.calls = 0


def similarity(a, b):
    if {a["id"], b["id"]} == {"refund-v1", "refund-v2"}:
        return 0.97
    wa, wb = set(a["text"].split()), set(b["text"].split())
    return len(wa & wb) / len(wa | wb)


def test_rerank_calls_once_each_and_sorts():
    scorer.calls = 0
    res = rerank("q", CANDS, scorer)
    assert scorer.calls == len(CANDS)
    assert [c["id"] for c, _ in res] == ["refund-v2", "refund-v1", "bank-times", "wallets", "riders"]


def test_rerank_ties_by_id():
    cands = [{"id": "b", "text": "x", "tokens": 1}, {"id": "a", "text": "y", "tokens": 1}]
    assert [c["id"] for c, _ in rerank("q", cands, lambda q, t: 0.5)] == ["a", "b"]


def test_mmr_lambda_one_is_plain_ranking():
    scored = rerank("q", CANDS, scorer)
    assert [c["id"] for c, _ in mmr_select(scored, similarity, 3, 1.0)] == ["refund-v2", "refund-v1", "bank-times"]


def test_mmr_skips_near_duplicates():
    scored = rerank("q", CANDS, scorer)
    picked = [c["id"] for c, _ in mmr_select(scored, similarity, 3, 0.6)]
    assert picked[0] == "refund-v2" and "refund-v1" not in picked
    assert len(mmr_select(scored, similarity, 10, 0.6)) == 5


def test_select_respects_min_score_and_budget():
    ids = select_passages("q", CANDS, scorer, similarity, budget=700, min_score=0.3)
    assert "riders" not in ids
    assert sum(c["tokens"] for c in CANDS if c["id"] in ids) <= 700
    assert ids[0] == "refund-v2" and "refund-v1" not in ids


def test_a_passage_that_does_not_fit_is_skipped_not_the_rest():
    ids = select_passages("q", CANDS, scorer, similarity, budget=460, min_score=0.3, lam=1.0)
    assert ids == ["refund-v2", "wallets"]


def test_nothing_good_means_nothing_sent():
    low = lambda q, t: 0.2
    assert select_passages("q", CANDS, low, similarity, budget=5000, min_score=0.3) == []
    assert select_passages("q", [], scorer, similarity, budget=5000, min_score=0.3) == []

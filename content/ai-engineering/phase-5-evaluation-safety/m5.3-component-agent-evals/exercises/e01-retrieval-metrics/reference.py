import math


def recall_at_k(retrieved, relevant, k):
    relevant = set(relevant)
    if not relevant:
        return 0.0
    return len(relevant & set(retrieved[:k])) / len(relevant)


def precision_at_k(retrieved, relevant, k):
    relevant = set(relevant)
    return sum(1 for r in retrieved[:k] if r in relevant) / k


def reciprocal_rank(retrieved, relevant):
    relevant = set(relevant)
    for rank, r in enumerate(retrieved, start=1):
        if r in relevant:
            return 1 / rank
    return 0.0


def ndcg_at_k(retrieved, relevant, k):
    relevant = set(relevant)
    if not relevant:
        return 0.0
    dcg = sum(1 / math.log2(i + 1) for i, r in enumerate(retrieved[:k], start=1) if r in relevant)
    ideal = sum(1 / math.log2(i + 1) for i in range(1, min(k, len(relevant)) + 1))
    return dcg / ideal


def evaluate(runs, k):
    n = len(runs)
    total = {"recall": 0.0, "precision": 0.0, "mrr": 0.0, "ndcg": 0.0}
    for run in runs:
        got, want = run["retrieved"], set(run["relevant"])
        total["recall"] += recall_at_k(got, want, k)
        total["precision"] += precision_at_k(got, want, k)
        total["mrr"] += reciprocal_rank(got, want)
        total["ndcg"] += ndcg_at_k(got, want, k)
    return {name: round(value / n, 3) for name, value in total.items()}

import math


def _dedupe(run):
    seen, out = set(), []
    for d in run:
        out.append(None if d in seen else d)
        seen.add(d)
    return out


def recall_at_k(run, relevant, k):
    if not relevant:
        raise ValueError("a query with no relevant documents cannot be scored")
    found = {d for d in run[:k] if d in relevant}
    return len(found) / len(relevant)


def precision_at_k(run, relevant, k):
    return sum(1 for d in _dedupe(run[:k]) if d in relevant) / k


def reciprocal_rank(run, relevant):
    for i, d in enumerate(run, start=1):
        if d in relevant:
            return 1 / i
    return 0.0


def ndcg_at_k(run, relevant, k):
    def gain(g, pos):
        return (2 ** g - 1) / math.log2(pos + 1)
    dcg = sum(gain(relevant.get(d, 0), i) for i, d in enumerate(_dedupe(run[:k]), start=1) if d is not None)
    best = sorted(relevant.values(), reverse=True)[:k]
    ideal = sum(gain(g, i) for i, g in enumerate(best, start=1))
    return dcg / ideal if ideal else 0.0


def evaluate(runs, golden, k):
    rows = []
    for q, rel in golden.items():
        run = runs.get(q, [])
        rows.append((q, recall_at_k(run, rel, k), precision_at_k(run, rel, k), reciprocal_rank(run, rel), ndcg_at_k(run, rel, k)))
    n = len(rows)
    return {"recall": sum(r[1] for r in rows) / n, "precision": sum(r[2] for r in rows) / n,
            "mrr": sum(r[3] for r in rows) / n, "ndcg": sum(r[4] for r in rows) / n,
            "failed": sorted(r[0] for r in rows if r[1] == 0)}

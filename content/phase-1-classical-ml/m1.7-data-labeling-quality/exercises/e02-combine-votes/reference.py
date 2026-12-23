from collections import defaultdict


def worker_accuracy(votes, gold, smoothing=1.0):
    right, seen = defaultdict(int), defaultdict(int)
    workers = {w for _, w, _ in votes}
    for item, worker, label in votes:
        if item in gold:
            seen[worker] += 1
            right[worker] += label == gold[item]
    return {w: (right[w] + smoothing) / (seen[w] + 2 * smoothing) if seen[w] else 0.5 for w in workers}


def _totals(votes, weight):
    totals = defaultdict(lambda: defaultdict(float))
    for item, worker, label in votes:
        totals[item][label] += weight(worker)
    return totals


def _decide(totals, min_margin):
    out = {}
    for item, scores in totals.items():
        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        best, second = ranked[0][1], ranked[1][1] if len(ranked) > 1 else 0.0
        out[item] = ranked[0][0] if best > 0 and best - second > min_margin else None
    return out


def majority_vote(votes):
    return _decide(_totals(votes, lambda w: 1.0), 0.0)


def weighted_vote(votes, accuracy, min_margin=0.0):
    return _decide(_totals(votes, lambda w: max(accuracy[w] - 0.5, 0.0)), min_margin)

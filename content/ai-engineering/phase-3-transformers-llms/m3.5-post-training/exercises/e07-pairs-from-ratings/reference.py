import numpy as np


def all_pairs(ratings, min_gap=1):
    pairs = []
    for q, scores in enumerate(ratings):
        for i in range(len(scores)):
            for j in range(i + 1, len(scores)):
                gap = scores[i] - scores[j]
                if gap != 0 and abs(gap) >= min_gap:
                    pairs.append((q, i, j) if gap > 0 else (q, j, i))
    return pairs


def best_against_worst(ratings, min_gap=1):
    pairs = []
    for q, scores in enumerate(ratings):
        if len(scores) < 2:
            continue
        best, worst = max(scores), min(scores)
        if best - worst == 0 or best - worst < min_gap:
            continue
        pairs.append((q, scores.index(best), scores.index(worst)))
    return pairs


def reward_accuracy(policy_good, policy_bad, ref_good, ref_bad):
    good = np.asarray(policy_good, float) - np.asarray(ref_good, float)
    bad = np.asarray(policy_bad, float) - np.asarray(ref_bad, float)
    if good.size == 0:
        raise ValueError("no pairs")
    return float((good > bad).mean())


def chosen_fell(policy_good, ref_good):
    diff = np.asarray(policy_good, float) - np.asarray(ref_good, float)
    if diff.size == 0:
        raise ValueError("no pairs")
    return float((diff < 0).mean())

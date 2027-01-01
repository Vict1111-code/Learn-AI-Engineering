def shingles(text, k=3):
    raise NotImplementedError


def jaccard(a, b):
    raise NotImplementedError


def near_duplicate_pairs(texts, threshold=0.8, k=3):
    seen, pairs = {}, []
    for j, t in enumerate(texts):              # placeholder: exact copies only
        if t in seen:
            pairs.append((seen[t], j))
        seen.setdefault(t, j)
    return pairs


def duplicate_groups(n, pairs):
    return list(range(n))

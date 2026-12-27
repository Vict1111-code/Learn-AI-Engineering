import re


def normalise(text):
    text = text.lower()
    text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def shingles(text, k=3):
    words = normalise(text).split()
    if not words:
        return set()
    if len(words) < k:
        return {tuple(words)}
    return {tuple(words[i:i + k]) for i in range(len(words) - k + 1)}


def jaccard(a, b, k=3):
    x, y = shingles(a, k), shingles(b, k)
    if not x and not y:
        return 0.0
    return len(x & y) / len(x | y)


def find_leaks(test, seen, threshold=0.8, k=3):
    out = []
    for t in test:
        best_id, best = None, -1.0
        for s in seen:
            score = jaccard(t["text"], s["text"], k)
            if score > best:
                best_id, best = s["id"], score
        if best_id is not None and best >= threshold:
            out.append((t["id"], best_id, round(best, 3)))
    return out


def dedupe(cases, threshold=0.8, k=3):
    kept, dropped = [], []
    for c in cases:
        match = next((kc for kc in kept if jaccard(c["text"], kc["text"], k) >= threshold), None)
        if match is None:
            kept.append(c)
        else:
            dropped.append((c["id"], match["id"]))
    return kept, dropped

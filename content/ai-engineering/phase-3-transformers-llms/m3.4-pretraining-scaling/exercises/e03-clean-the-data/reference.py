import hashlib


def normalize(text):
    return " ".join("".join(c if c.isalnum() else " " for c in text.lower()).split())


def exact_duplicates(docs):
    seen, keep = set(), []
    for i, doc in enumerate(docs):
        h = hashlib.sha256(normalize(doc).encode()).digest()
        if h not in seen:
            seen.add(h)
            keep.append(i)
    return keep


def shingles(text, n=5):
    words = normalize(text).split()
    if not words:
        return set()
    if len(words) < n:
        return {" ".join(words)}
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a, b):
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def _hash(s, i):
    return int.from_bytes(hashlib.blake2b(s.encode(), digest_size=8, salt=i.to_bytes(16, "little")).digest(), "little")


def minhash(shingle_set, k=64):
    return [min((_hash(s, i) for s in shingle_set), default=2 ** 64) for i in range(k)]


def similarity(a, b):
    return sum(x == y for x, y in zip(a, b)) / len(a)


def near_duplicates(docs, threshold=0.7, k=64):
    kept, signatures = [], []
    for i, doc in enumerate(docs):
        sig = minhash(shingles(doc), k)
        if all(similarity(sig, other) < threshold for other in signatures):
            kept.append(i)
            signatures.append(sig)
    return kept


def looks_like_prose(text):
    words = text.split()
    if len(words) < 20:
        return False
    mean = sum(map(len, words)) / len(words)
    visible = [c for c in text if not c.isspace()]
    letters = sum(c.isalpha() for c in visible) / len(visible)
    return 3 <= mean <= 10 and letters >= 0.7

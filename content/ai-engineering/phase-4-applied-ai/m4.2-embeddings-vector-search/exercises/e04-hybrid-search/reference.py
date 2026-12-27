import math
import re
from collections import Counter


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = {d: Counter(tokenize(t)) for d, t in docs.items()}
        self.length = {d: sum(c.values()) for d, c in self.tf.items()}
        self.avg = sum(self.length.values()) / len(docs) if docs else 0.0
        self.df = Counter(term for c in self.tf.values() for term in c)
        self.n = len(docs)

    def idf(self, term):
        n = self.df.get(term, 0)
        return math.log(1 + (self.n - n + 0.5) / (n + 0.5))

    def score(self, query, doc_id):
        tf, length, s = self.tf[doc_id], self.length[doc_id], 0.0
        for term in set(tokenize(query)):
            f = tf.get(term, 0)
            if f:
                s += self.idf(term) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg))
        return s

    def search(self, query, k, allowed=None):
        ids = self.tf if allowed is None else [d for d in self.tf if d in allowed]
        scored = [(d, self.score(query, d)) for d in ids]
        scored = [p for p in scored if p[1] > 0]
        scored.sort(key=lambda p: (-p[1], p[0]))
        return [d for d, _ in scored[:k]]


def rrf(rankings, k=60):
    score = {}
    for ranking in rankings:
        for rank, d in enumerate(ranking, start=1):
            score[d] = score.get(d, 0.0) + 1 / (k + rank)
    return sorted(score, key=lambda d: (-score[d], d))


def hybrid_search(query, query_vector, bm25, vectors, k, where=None, metadata=None, depth=20):
    allowed = set(vectors)
    if where:
        allowed = {d for d in allowed if all((metadata or {}).get(d, {}).get(f) == v for f, v in where.items())}
    keyword = bm25.search(query, depth, allowed=allowed)
    dense = sorted(allowed, key=lambda d: (-sum(x * y for x, y in zip(query_vector, vectors[d])), d))[:depth]
    return rrf([keyword, dense])[:k]

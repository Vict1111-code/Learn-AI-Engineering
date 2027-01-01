import hashlib

import numpy as np


def cache_key(model, version, kind, text):
    return hashlib.sha256("\n".join([model, version, kind, text]).encode("utf-8")).hexdigest()


def _unit(v):
    v = np.asarray(v, dtype=np.float64)
    n = np.linalg.norm(v)
    if n == 0:
        raise ValueError("a vector of length 0 has no direction")
    return v / n


class EmbeddingStore:
    PREFIXES = {"query": "query: ", "passage": "passage: "}

    def __init__(self, embed, model, version, batch_size=16):
        self.embed, self.model, self.version, self.batch_size = embed, model, version, batch_size
        self.cache = {}
        self.calls = 0
        self.sent = 0

    def embed_texts(self, texts, kind):
        if kind not in self.PREFIXES:
            raise ValueError(f"unknown kind {kind!r}")
        keys = [cache_key(self.model, self.version, kind, t) for t in texts]
        todo, seen = [], set()
        for k, t in zip(keys, texts):
            if k not in self.cache and k not in seen:
                seen.add(k)
                todo.append((k, t))
        for i in range(0, len(todo), self.batch_size):
            batch = todo[i:i + self.batch_size]
            vectors = self.embed([self.PREFIXES[kind] + t for _, t in batch])
            self.calls += 1
            self.sent += len(batch)
            for (k, _), v in zip(batch, vectors):
                self.cache[k] = _unit(v)
        return [self.cache[k] for k in keys]


def truncate(vector, dims):
    return _unit(np.asarray(vector, dtype=np.float64)[:dims])


def stale_rows(rows, model, version):
    return sorted(r["id"] for r in rows if r["embed_model"] != model or r["embed_version"] != version)

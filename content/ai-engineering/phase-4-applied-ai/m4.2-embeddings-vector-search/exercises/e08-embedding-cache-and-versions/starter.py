import hashlib

import numpy as np


def cache_key(model, version, kind, text):
    return hashlib.sha256(text.encode()).hexdigest()


class EmbeddingStore:
    PREFIXES = {"query": "query: ", "passage": "passage: "}

    def __init__(self, embed, model, version, batch_size=16):
        self.embed = embed
        self.calls = 0
        self.sent = 0

    def embed_texts(self, texts, kind):
        self.calls += 1
        self.sent += len(texts)
        return [np.asarray(v, dtype=float) for v in self.embed(list(texts))]


def truncate(vector, dims):
    return vector[:dims]


def stale_rows(rows, model, version):
    return sorted(r["id"] for r in rows if r["embed_model"] != model)

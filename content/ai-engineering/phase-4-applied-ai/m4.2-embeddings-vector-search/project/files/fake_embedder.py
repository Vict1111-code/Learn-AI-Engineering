"""An offline embedding model for tests and for working without an API key. Synthetic and deterministic; costs nothing.

It is NOT a real model. It maps words to a few "meaning groups" (so that "parcel" and "package" land close together),
hashes every other word into the remaining dimensions, and returns unit vectors. That is enough to test your
pipeline, your index and your evaluation code. Report real-model numbers only from a real model.

    from fake_embedder import FakeEmbedder
    emb = FakeEmbedder(dims=64)
    vectors = emb.embed(["my parcel never came", "the package did not arrive"])
    print(emb.model, len(vectors[0]), emb.calls, emb.tokens)
"""
import hashlib
import math
import re

GROUPS = [
    {"parcel", "package", "delivery", "deliver", "delivered", "shipment", "order", "arrive", "arrived", "came", "courier", "rider"},
    {"refund", "money", "back", "reimburse", "repay", "charged", "charge", "debit", "debited", "twice"},
    {"password", "pin", "login", "log", "sign", "account", "locked", "reset"},
    {"late", "delay", "delayed", "slow", "waiting", "never", "not", "missing", "lost"},
    {"cancel", "cancellation", "stop", "end", "unsubscribe", "close"},
    {"card", "bank", "transfer", "payment", "pay", "paid", "wallet", "ussd"},
    {"address", "location", "area", "street", "city", "move", "moved"},
    {"damaged", "broken", "spoilt", "spoiled", "torn", "wrong", "faulty"},
]


class FakeEmbedder:
    def __init__(self, dims=64, version="fake-embed-1"):
        if dims < len(GROUPS) + 8:
            raise ValueError(f"dims must be at least {len(GROUPS) + 8}")
        self.dims, self.model = dims, version
        self.calls = self.tokens = 0

    def _vector(self, text):
        v = [0.0] * self.dims
        words = re.findall(r"[a-z0-9]+", text.lower())
        for w in words:
            for g, group in enumerate(GROUPS):
                if w in group:
                    v[g] += 1.0
            h = int(hashlib.sha256(w.encode()).hexdigest(), 16)
            v[len(GROUPS) + h % (self.dims - len(GROUPS))] += 0.5
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]

    def embed(self, texts, kind="passage"):
        """kind is "query" or "passage", like the prefixes real models use. This fake treats both the same."""
        if kind not in ("query", "passage"):
            raise ValueError("kind must be 'query' or 'passage'")
        self.calls += 1
        self.tokens += sum(len(t.split()) for t in texts)
        return [self._vector(t) for t in texts]

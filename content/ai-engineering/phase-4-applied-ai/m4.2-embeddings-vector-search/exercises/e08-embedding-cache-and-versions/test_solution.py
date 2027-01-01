import hashlib

import numpy as np
import pytest
from solution import EmbeddingStore, cache_key, stale_rows, truncate


class FakeEmbedder:
    """Turns each string into 8 numbers taken from its SHA-256, and records every call."""

    def __init__(self):
        self.batches = []

    def __call__(self, strings):
        self.batches.append(list(strings))
        out = []
        for s in strings:
            if s.endswith("EMPTY"):
                out.append([0.0] * 8)
            else:
                out.append([b - 127.5 for b in hashlib.sha256(s.encode()).digest()[:8]])
        return out


def test_cache_key():
    assert cache_key("m", "1", "query", "hi") == hashlib.sha256(b"m\n1\nquery\nhi").hexdigest()
    assert cache_key("m", "1", "query", "hi") != cache_key("m", "2", "query", "hi")
    assert cache_key("m", "1", "query", "hi") != cache_key("m", "1", "passage", "hi")


def test_prefixes_batches_and_normalisation():
    fake = FakeEmbedder()
    store = EmbeddingStore(fake, "e5-small", "2", batch_size=2)
    vecs = store.embed_texts(["buy data", "check balance", "roaming"], "passage")
    assert fake.batches == [["passage: buy data", "passage: check balance"], ["passage: roaming"]]
    assert store.calls == 2 and store.sent == 3
    assert all(np.linalg.norm(v) == pytest.approx(1.0) for v in vecs)


def test_the_cache_saves_calls_and_keeps_the_order():
    fake = FakeEmbedder()
    store = EmbeddingStore(fake, "e5-small", "2")
    first = store.embed_texts(["buy data", "roaming"], "query")
    again = store.embed_texts(["roaming", "buy data", "roaming", "new question", "new question"], "query")
    assert store.calls == 2 and store.sent == 3
    assert fake.batches[1] == ["query: new question"]
    assert np.allclose(again[0], first[1]) and np.allclose(again[1], first[0]) and np.allclose(again[3], again[4])


def test_query_and_passage_are_different_vectors():
    store = EmbeddingStore(FakeEmbedder(), "e5-small", "2")
    q = store.embed_texts(["buy data"], "query")[0]
    p = store.embed_texts(["buy data"], "passage")[0]
    assert not np.allclose(q, p) and store.calls == 2


def test_bad_input():
    store = EmbeddingStore(FakeEmbedder(), "e5-small", "2")
    with pytest.raises(ValueError):
        store.embed_texts(["x"], "document")
    with pytest.raises(ValueError):
        store.embed_texts(["EMPTY"], "query")


def test_truncate():
    v = truncate(np.array([3.0, 4.0, 100.0]), 2)
    assert v.tolist() == pytest.approx([0.6, 0.8])
    with pytest.raises(ValueError):
        truncate(np.array([0.0, 0.0, 1.0]), 2)


def test_stale_rows():
    rows = [{"id": "a3", "embed_model": "e5-small", "embed_version": "1"},
            {"id": "a1", "embed_model": "e5-small", "embed_version": "2"},
            {"id": "a2", "embed_model": "old-model", "embed_version": "2"}]
    assert stale_rows(rows, "e5-small", "2") == ["a2", "a3"]
    assert stale_rows([], "e5-small", "2") == []

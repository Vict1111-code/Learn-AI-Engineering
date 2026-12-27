import math


def normalize(v):
    n = math.sqrt(sum(x * x for x in v))
    if n == 0:
        raise ValueError("a zero vector has no direction")
    return [x / n for x in v]


def cosine(a, b):
    if len(a) != len(b):
        raise ValueError("vectors have different lengths")
    return sum(x * y for x, y in zip(normalize(a), normalize(b)))


class Index:
    def __init__(self):
        self.vectors = {}
        self.model = None
        self.dims = None

    def add(self, doc_id, vector, model):
        if self.model is not None and model != self.model:
            raise ValueError(f"index holds {self.model} vectors, not {model}")
        if self.dims is not None and len(vector) != self.dims:
            raise ValueError("wrong vector length")
        self.model, self.dims = model, len(vector)
        self.vectors[doc_id] = normalize(vector)

    def search(self, query, k):
        if self.dims is not None and len(query) != self.dims:
            raise ValueError("wrong query length")
        q = normalize(query)
        scored = [(d, sum(x * y for x, y in zip(q, v))) for d, v in self.vectors.items()]
        scored.sort(key=lambda p: (-p[1], p[0]))
        return scored[:k]

    def duplicates(self, threshold):
        ids = sorted(self.vectors)
        out = []
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                s = sum(x * y for x, y in zip(self.vectors[a], self.vectors[b]))
                if s >= threshold - 1e-12:
                    out.append((a, b))
        return out

    def __len__(self):
        return len(self.vectors)

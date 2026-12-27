import math


def normalize(v):
    raise NotImplementedError


def cosine(a, b):
    raise NotImplementedError


class Index:
    def __init__(self):
        self.vectors = {}
        self.model = None

    def add(self, doc_id, vector, model):
        raise NotImplementedError

    def search(self, query, k):
        raise NotImplementedError

    def duplicates(self, threshold):
        raise NotImplementedError

    def __len__(self):
        return len(self.vectors)

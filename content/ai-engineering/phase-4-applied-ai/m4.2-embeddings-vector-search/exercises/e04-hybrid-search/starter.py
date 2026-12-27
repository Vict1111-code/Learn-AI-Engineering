import math
import re


def tokenize(text):
    raise NotImplementedError


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        raise NotImplementedError

    def idf(self, term):
        raise NotImplementedError

    def score(self, query, doc_id):
        raise NotImplementedError

    def search(self, query, k, allowed=None):
        raise NotImplementedError


def rrf(rankings, k=60):
    raise NotImplementedError


def hybrid_search(query, query_vector, bm25, vectors, k, where=None, metadata=None, depth=20):
    raise NotImplementedError

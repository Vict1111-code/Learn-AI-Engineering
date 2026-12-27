import random


def kmeans(vectors, k, iterations, seed):
    raise NotImplementedError


def exact_search(ids, vectors, query, k):
    raise NotImplementedError


class IVFIndex:
    def __init__(self, n_lists, seed=0, iterations=10):
        self.n_lists, self.seed, self.iterations = n_lists, seed, iterations
        self.last_scanned = 0

    def build(self, ids, vectors):
        raise NotImplementedError

    def search(self, query, k, nprobe):
        raise NotImplementedError


def recall_vs_exact(index, ids, vectors, queries, k, nprobe):
    raise NotImplementedError

import math


def recall_at_k(retrieved, relevant, k):
    raise NotImplementedError


def precision_at_k(retrieved, relevant, k):
    raise NotImplementedError


def reciprocal_rank(retrieved, relevant):
    raise NotImplementedError


def ndcg_at_k(retrieved, relevant, k):
    raise NotImplementedError


def evaluate(runs, k):
    raise NotImplementedError

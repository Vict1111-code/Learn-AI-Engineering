import math


def recall_at_k(run, relevant, k):
    raise NotImplementedError


def precision_at_k(run, relevant, k):
    raise NotImplementedError


def reciprocal_rank(run, relevant):
    raise NotImplementedError


def ndcg_at_k(run, relevant, k):
    raise NotImplementedError


def evaluate(runs, golden, k):
    raise NotImplementedError

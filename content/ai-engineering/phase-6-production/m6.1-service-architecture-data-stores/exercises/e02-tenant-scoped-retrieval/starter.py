import math


def cosine(a, b):
    raise NotImplementedError


def allowed(doc, tenant, is_staff):
    raise NotImplementedError


def search(docs, query_vector, tenant, is_staff=False, k=3, min_score=0.0, since=None):
    raise NotImplementedError


def leaked(results, docs, tenant):
    raise NotImplementedError

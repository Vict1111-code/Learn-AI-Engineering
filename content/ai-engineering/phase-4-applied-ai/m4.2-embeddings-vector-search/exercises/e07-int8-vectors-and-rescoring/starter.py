import numpy as np


def quantize(vectors):
    raise NotImplementedError


def dequantize(codes, low, scale):
    raise NotImplementedError


def top_k(query, matrix, k):
    scores = matrix @ query
    return [int(i) for i in np.argsort(scores)[:k]]


def search_with_rescore(query, codes, low, scale, full, k, candidates):
    raise NotImplementedError


def recall(found, exact):
    raise NotImplementedError


def memory_bytes(n, dims):
    return {"float32": n * dims * 4, "int8": n * dims}

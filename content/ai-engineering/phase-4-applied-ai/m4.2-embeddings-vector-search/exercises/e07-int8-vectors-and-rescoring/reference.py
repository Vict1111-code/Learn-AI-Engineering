import numpy as np


def quantize(vectors):
    v = np.asarray(vectors, dtype=np.float64)
    low = v.min(axis=0)
    span = v.max(axis=0) - low
    scale = np.where(span > 0, span / 255.0, 1.0)
    codes = np.clip(np.round((v - low) / scale), 0, 255).astype(np.uint8)
    return codes, low, scale


def dequantize(codes, low, scale):
    return codes.astype(np.float64) * scale + low


def top_k(query, matrix, k):
    scores = (np.asarray(matrix, dtype=np.float64) @ np.asarray(query, dtype=np.float64)).tolist()
    return sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:k]


def search_with_rescore(query, codes, low, scale, full, k, candidates):
    shortlist = top_k(query, dequantize(codes, low, scale), candidates)
    exact = (np.asarray(full, dtype=np.float64)[shortlist] @ np.asarray(query, dtype=np.float64)).tolist()
    order = sorted(range(len(shortlist)), key=lambda j: (-exact[j], shortlist[j]))[:k]
    return [shortlist[j] for j in order]


def recall(found, exact):
    return len(set(found) & set(exact)) / len(exact)


def memory_bytes(n, dims):
    return {"float32": n * dims * 4, "int8": n * dims + 2 * dims * 4}

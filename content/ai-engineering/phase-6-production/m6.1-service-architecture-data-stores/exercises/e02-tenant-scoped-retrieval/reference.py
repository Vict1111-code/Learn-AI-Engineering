import math


def cosine(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    if not a or not b or na == 0 or nb == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def allowed(doc, tenant, is_staff):
    return doc["tenant"] == tenant and (doc["visibility"] == "public" or is_staff)


def search(docs, query_vector, tenant, is_staff=False, k=3, min_score=0.0, since=None):
    scored = []
    for d in docs:
        if not allowed(d, tenant, is_staff) or (since is not None and d["updated"] < since):
            continue
        s = round(cosine(query_vector, d["vector"]), 3)
        if s >= min_score:
            scored.append((d["id"], s))
    scored.sort(key=lambda x: (-x[1], x[0]))
    return scored[:k]


def leaked(results, docs, tenant):
    owner = {d["id"]: d["tenant"] for d in docs}
    return [i for i, _ in results if owner.get(i) != tenant]

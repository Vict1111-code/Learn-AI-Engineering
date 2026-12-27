# E02. Tenant-scoped retrieval

**Scenario.** One vector store holds help articles for several shops. Every search must be limited to the caller's shop, and to documents the caller may see, **before** ranking, or another shop's policy can end up in an answer. You write the search function the service calls.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`. A document is a dict `{"id", "tenant", "vector", "visibility", "updated"}` where `visibility` is `"public"` or `"staff"` and `updated` is an ISO date string.

- `cosine(a, b)`: the cosine similarity of two lists of numbers; `0.0` if either has length zero.
- `allowed(doc, tenant, is_staff)`: `True` if the document belongs to `tenant` and is either public or the caller is staff.
- `search(docs, query_vector, tenant, is_staff=False, k=3, min_score=0.0, since=None)`: the top `k` allowed documents with a cosine of at least `min_score` (and, if `since` is given, `updated >= since`), as a list of `(id, score)` with the score rounded to 3 places, best first; break ties by id. Filter **before** ranking.
- `leaked(results, docs, tenant)`: the ids in `results` (a list of `(id, score)`) whose document belongs to another tenant. A correct `search` always gives `[]`.

**What if** you ranked first and filtered after, as some vector stores do by default? Ask for the top 3, and the top 3 may all belong to another shop: after filtering, the caller gets nothing, or fewer results than exist. Filter inside the search, so `k` results come back whenever `k` allowed matches exist.

# E04. Hybrid search with filters: keywords, vectors and RRF

**Scenario.** Customers of an online pharmacy type product names and codes ("Augmentin 625", "ORD-554433") as often as questions ("tablets for a running nose"). Embeddings handle the questions; keywords handle the names and codes. You write keyword scoring with BM25, merge it with a vector ranking using reciprocal rank fusion, and apply filters (language, stock) **inside** the search, so a rare filter value still returns results.

Only the Python standard library is needed.

**Task.**

- `tokenize(text)`: lower-case, then split into runs of letters and digits (`re.findall(r"[a-z0-9]+", ...)`). "ORD-554433" becomes `["ord", "554433"]`.
- `class BM25(docs, k1=1.5, b=0.75)` where `docs` is `{doc_id: text}`:
  - `idf(term) = log(1 + (N - n + 0.5) / (n + 0.5))`, with `N` documents and `n` documents containing the term.
  - `score(query, doc_id)`: the sum over the query's terms (each distinct term once) of `idf × tf × (k1 + 1) / (tf + k1 × (1 − b + b × len / avg_len))`, where `tf` is how often the term occurs in the document, `len` its number of tokens and `avg_len` the average over all documents.
  - `search(query, k, allowed=None)`: the `k` best documents with a score above 0, best first, ties by id. If `allowed` is a set, only those ids are considered.
- `rrf(rankings, k=60)`: reciprocal rank fusion of several ranked lists, ties by id.
- `hybrid_search(query, query_vector, bm25, vectors, k, where=None, metadata=None, depth=20)`: `vectors` is `{doc_id: unit vector}`. `where` is a dict such as `{"lang": "fr"}` matched against `metadata[doc_id]`. Filter **first**, then take the top `depth` from BM25 and the top `depth` by dot product among the allowed documents, fuse them with `rrf`, and return the top `k` ids.

**What if** you searched the top 20 first and filtered afterwards? If only 2 of 300 products are in stock in a small state, the top 20 will usually contain neither, and the customer sees no results. One test builds exactly this case.

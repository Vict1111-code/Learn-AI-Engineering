---
id: c03
title: Vector storage, indexes and filtering
minutes: 55
---

## In plain words

Think of a library where books are shelved by subject, so books about the same thing sit close together. A quick librarian looks only at the nearest shelves, which is nearly always good enough and much faster than walking the whole building. Now you ask for ten books, but only from the children's section. If the librarian first grabs the forty nearest books and then throws away the grown-up ones, you may go home with three. The one thing to remember: say which books you are allowed before the librarian picks the closest, not after.

## Concept

Retrieval (Phase 3) needs a place to keep embeddings and find the nearest ones to a query quickly. You have two broad choices:

- **A vector extension in the database you already run**, most often **pgvector** for Postgres. Embeddings sit in a `vector` column next to the document's other columns, and a search is an ordinary SQL query: `ORDER BY embedding <=> :query LIMIT 5`. One system to back up, secure and keep consistent; joins and filters are plain SQL.
- **A dedicated vector database** (Qdrant, Weaviate, Milvus, Pinecone and others). Built for vector search first, often with more index types, built-in hybrid search and easier scaling to hundreds of millions of vectors. In exchange you run and secure a second system and keep it in step with your main database.

For most products, start with pgvector. Move when you have measured a need: vector counts or query rates that Postgres struggles with, or a feature you cannot do without. Whichever you choose, the hard parts are the same, and they are what this lesson is about: exact versus approximate search, and filtering.

## Deep dive

**Exact search** compares the query with every vector. The results are perfect, and for a few tens of thousands of vectors it is fast enough. It is what pgvector does when there is no index, and what this module's project does in Python.

**Approximate nearest neighbour (ANN) indexes** trade a little accuracy (recall) for a lot of speed. pgvector offers two:

- **HNSW** builds a layered graph you walk towards the query. Good speed and recall, slower to build and uses more memory. You can create it on an empty table. The `hnsw.ef_search` setting (default 40) controls how many candidates the search keeps: higher means better recall and slower queries.
- **IVFFlat** splits vectors into lists around centres and searches only the nearest few lists (`ivfflat.probes`). Faster to build and smaller, but lower recall at the same speed, and it should be built after the table has data, because the centres come from that data.

Measure recall on your own data: run exact search for a sample of queries, compare with the index's results, and tune until recall is high enough (for example 0.95) at a speed you accept.

**Filtering is where ANN bites.** Real searches always carry conditions: this tenant, public documents only, updated this year. With an approximate index, Postgres finds the nearest candidates first and applies the `WHERE` clause **after**. The pgvector README gives the example directly: if a condition matches 10% of rows, an HNSW search with the default `ef_search` of 40 returns only about 4 rows on average. Ask for 10 results, get 4, and never notice. Worse, the missing 6 may have been the best answers for that tenant.

Fixes, roughly in order of how often you will use them:

- **Iterative index scans** (pgvector 0.8 and later): the index keeps scanning until enough rows pass the filter, with `strict_order` or `relaxed_order`.
- **Partial indexes** for a condition you query often, such as one index per large tenant (`WHERE tenant_id = 'kora'`), or **partitioning** the table by tenant so each search runs over one tenant's vectors.
- A higher `ef_search` or more `probes`, which helps a little and costs speed.
- Exact search with a normal index on `tenant_id` when each tenant has few documents: the filter cuts the rows down first, and exact search over a few thousand vectors is cheap.

Dedicated vector databases have the same problem and their own answers (filter-aware indexes, payload indexes, one collection or namespace per tenant). Read how yours handles it before you trust a filtered top 10.

**Keep metadata with the vector.** Store the tenant, visibility, document id, chunk position, the text, the embedding model's name and the time it was embedded. You need the model name because embeddings from different models cannot be compared: when you change models, you re-embed everything, usually into a new column or index, and switch over when it is complete.

**Hybrid search.** Embeddings are weak on exact names, codes and rare words, such as a product code like `KT-200`. Combining vector search with keyword search (Postgres full-text search, or BM25 in a search engine) and merging the two rankings, as in Phase 3, often beats either alone.

## Technical example

Simulate what post-filtering does. One shared index holds 1,000 vectors, 10% of them from tenant `kora`. The ANN step returns its 40 nearest candidates; only then is the tenant filter applied:

```python
import math, random

rng = random.Random(3)
def unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]

docs = [{"id": i, "tenant": "kora" if i % 10 == 0 else "other", "vec": unit([rng.gauss(0, 1) for _ in range(16)])}
        for i in range(1000)]
query = unit([rng.gauss(0, 1) for _ in range(16)])
score = lambda d: sum(a * b for a, b in zip(d["vec"], query))

candidates = sorted(docs, key=score, reverse=True)[:40]           # the index's ef_search = 40
post = [d["id"] for d in candidates if d["tenant"] == "kora"][:10]
pre = [d["id"] for d in sorted((d for d in docs if d["tenant"] == "kora"), key=score, reverse=True)[:10]]

print("asked for 10, post-filter returned:", len(post), post)
print("filter first returned:", len(pre), pre)
print("best kora documents missed by post-filter:", sorted(set(pre) - set(post)))
```

It prints:

```text
asked for 10, post-filter returned: 6 [430, 900, 270, 380, 760, 510]
filter first returned: 10 [430, 900, 270, 380, 760, 510, 800, 740, 20, 990]
best kora documents missed by post-filter: [20, 740, 800, 990]
```

The post-filtered search returns 6 of the 10 results asked for, with no error and no warning; the tenant's 7th to 10th best matches are simply missing. A tenant with 1% of the vectors instead of 10% would usually get nothing back. Filtering first returns all 10.

## Real-life scenario

A legal-tech company put every client's contracts into one dedicated vector index and filtered by client after the search. Small clients complained that the assistant "could not find" clauses they knew were there. The engineers checked: for a client with 0.5% of the vectors, a top-50 search usually returned zero or one of that client's chunks, and the model answered from nothing. They moved large clients to their own namespaces, used filter-aware search for the rest, and added a check to their eval suite (Module 5.3) that counted how many results came back for each test client.

**What if** they had measured recall per tenant from the start? The gap would have shown up in the first week, as a number, instead of as complaints months later.

## Common mistakes

- Trusting an approximate index with a `WHERE` clause without checking how many rows come back.
- Never measuring recall against exact search.
- Mixing embeddings from two models in one column.
- Building IVFFlat on an empty or tiny table.
- Moving to a dedicated vector database before measuring that Postgres is the bottleneck.
- Relying on vectors alone for codes, names and ids.

## Check yourself

1. Give one reason to start with pgvector and one reason to move to a dedicated vector database later.
2. Why can a filtered approximate search return fewer results than you asked for?
3. Name three ways to fix that, and when each fits.
4. You switch embedding models. Describe how to move a live index without a broken period.

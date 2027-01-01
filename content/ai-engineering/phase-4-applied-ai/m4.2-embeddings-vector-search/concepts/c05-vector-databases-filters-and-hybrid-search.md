---
id: c05
title: "Vector databases, filters and hybrid search"
minutes: 70
---

## In plain words

A real shop search needs more than "closest in meaning". A customer wants shoes in size 42, in stock, under a price, and sometimes types an exact product code that must match letter for letter. A vector database keeps the meaning, the labels and the text together, so it can filter and search in one step. Keyword search is the friend who is great with names and codes, meaning search is the friend who understands what you mean, and asking both and merging their lists beats either alone. **Remember: filter inside the search, and combine keywords with meaning.**

## Concept

A vector index alone answers one question: which vectors are closest? A real search needs more. "Closest *among articles in French*." "Closest *that this customer is allowed to see*." "Closest, but the query contains an order number, so an exact word match must win." A **vector database**, or a vector extension to an ordinary database such as **pgvector** for Postgres, stores the vectors together with the text and its **metadata**, keeps the index up to date as rows change, and lets you combine vector search with filters and ordinary queries.

The second half of this lesson is **hybrid search**. Embeddings understand meaning but are poor at exact things: codes, names, rare words. Classic keyword search (**BM25**) is the opposite. Running both and merging the two result lists beats either one on most real data, and the merge, **reciprocal rank fusion**, takes five lines.

## Deep dive

**Postgres with pgvector.** If your app already uses Postgres (Supabase does), pgvector is often the simplest good choice: one database, transactions, backups and permissions you already have. You add a column of type `vector(768)`, insert vectors next to the text, and order by a distance operator: `<=>` is cosine distance, `<->` Euclidean distance, `<#>` negative inner product. Without an index the query is exact search; `CREATE INDEX ... USING hnsw (embedding vector_cosine_ops)` adds an HNSW index, and `ivfflat` an IVF one. `SET hnsw.ef_search = 100` changes the recall/speed trade of lesson 4 for a session.

**Dedicated vector databases** (Qdrant, Weaviate, Milvus, Pinecone and others) are built for large collections, fast filtering and scaling across machines. Choose by your size, your team and what you already run, not by fashion. Ten million vectors fit comfortably in Postgres on one good machine.

**Filters, and why they are tricky.** An approximate index finds, say, the 40 nearest neighbours. If you then remove everything that is not in French (**post-filtering**) and only 5% of articles are in French, you are left with about two results, or none. **Pre-filtering** (search only within the allowed rows) is correct but can make the index walk much further. Good databases handle filters inside the index search; check how yours does it, and test a query with a rare filter value. For **permissions** ("rows this user may see"), never filter only in application code after the search: a bug there leaks documents. Put the rule in the query itself, for example with Postgres row-level security.

**BM25 in plain words.** A document scores high for a query when it contains the query's words, more so for **rare** words (a word in every document tells you nothing), with diminishing returns when a word repeats, and adjusted for document length so long documents do not win just by being long. Two settings: `k1` (how fast repeats stop counting, around 1.2 to 2) and `b` (how much length matters, around 0.75). Postgres has full-text search built in; libraries such as `rank_bm25` and every search engine (Elasticsearch, OpenSearch) implement BM25.

**Reciprocal rank fusion (RRF).** Scores from BM25 and from cosine similarity are on different scales, so you cannot just add them. RRF ignores the scores and uses positions: each document gets `1 / (k + rank)` from each list it appears in, with `k` usually 60, and the sums decide the final order. A document that is near the top of both lists wins; one that is first in one list and absent from the other still does well. It needs no tuning and is hard to beat.

**After fusion, rerank.** Hybrid search gives a good candidate list of, say, 50. A cross-encoder (lesson 2) can rerank them more precisely before you show the top 5. Module 4.3 adds this to a RAG pipeline.

## Technical example

The SQL for pgvector (it needs a Postgres server with the extension, so it is shown, not run):

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE articles (
  id bigserial PRIMARY KEY,
  body text NOT NULL,
  lang text NOT NULL,
  embedding vector(768) NOT NULL,
  embed_model text NOT NULL
);
CREATE INDEX ON articles USING hnsw (embedding vector_cosine_ops);
SET hnsw.ef_search = 100;
SELECT id, 1 - (embedding <=> $1) AS similarity
FROM articles
WHERE lang = 'fr'
ORDER BY embedding <=> $1
LIMIT 5;
```

Reciprocal rank fusion of a keyword list and a vector list:

```python
def rrf(*ranked_lists, k=60):
    score = {}
    for ranking in ranked_lists:
        for rank, doc in enumerate(ranking, start=1):
            score[doc] = score.get(doc, 0.0) + 1 / (k + rank)
    return sorted(score, key=lambda d: (-score[d], d))

keyword = ["ORD-policy", "refunds", "late-delivery"]       # BM25 found the order-number page first
vector = ["late-delivery", "missing-parcel", "refunds"]    # embeddings found pages about the meaning
print(rrf(keyword, vector))
```

It prints:

```text
['late-delivery', 'refunds', 'ORD-policy', 'missing-parcel']
```

"late-delivery" and "refunds" appear in both lists, so they lead. The page that only keyword search found, and the one that only vector search found, are still in the merged list. Exercise 4 adds BM25 and filters around this.

## Real-life scenario

An online pharmacy in Abuja searches its product catalogue with embeddings. A customer types "Augmentin 625", and the results are three other antibiotics and an article about infections: the meaning is close, but the exact product, whose name the embedding model barely knows, is fourth. With hybrid search, BM25 puts the exact product first, RRF keeps it near the top, and the related products follow.

What if the pharmacy had also filtered "in stock in this state" *after* an approximate search for the top 20? In smaller states, where only a few hundred products are stocked, most of the 20 would be removed, and customers would see "no results" for products that are on the shelf. The filter has to be part of the search itself.

## Common mistakes

- Filtering after an approximate search, so rare filter values return almost nothing.
- Enforcing permissions in application code instead of in the query.
- Adding BM25 and cosine scores together as if they were on one scale.
- Using only vector search for catalogues full of names, codes and numbers.
- Choosing a specialised vector database before checking whether Postgres with pgvector is enough.
- Forgetting to store the embedding model name in the table.

## Check yourself

1. What do the pgvector operators `<=>`, `<->` and `<#>` compute?
2. Why can post-filtering return too few results? What is the alternative, and what does it cost?
3. What if a document is first in the keyword list and absent from the vector list? Where does RRF put it, roughly?
4. Which queries in your own project would keyword search answer better than embeddings?

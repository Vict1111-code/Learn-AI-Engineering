# Worked examples: Embeddings and vector search

## Example 1. Which search for which query?

| Query | Best tool | Why |
|---|---|---|
| "my parcel never came" | embeddings | meaning, no fixed words; the article says "delivery did not arrive" |
| "ORD-554433" | keywords (BM25) | an exact code; an embedding model has never seen it |
| "Augmentin 625" | both, fused | a product name plus a strength; keywords find it, embeddings find similar products |
| "how do I *not* get charged" | embeddings, then check | negation is weak in many embedding models; test it in your golden set |
| "in French, about refunds" | embeddings + a filter | the language is metadata, not meaning |

**Scenario.** *Your search is great on questions and useless on order numbers.* You built vector search only. Add BM25 and fuse with RRF (lesson 5, E04); measure both kinds of query separately in your golden set.

## Example 2. Sizing an index before you build it

```python
docs, chunks_per_doc, dims = 250_000, 6, 1024
vectors = docs * chunks_per_doc
gb = vectors * dims * 4 / 1e9
print(f"{vectors:,} vectors, {gb:.1f} GB as float32, {gb / 4:.1f} GB as int8")
```

It prints:

```text
1,500,000 vectors, 6.1 GB as float32, 1.5 GB as int8
```

**Scenario.** *The plan is a small cloud server with 4 GB of memory.* Float32 vectors alone do not fit, before the HNSW links and the database itself. The choices are a larger server, int8 quantization with re-scoring, fewer dimensions (Matryoshka), or fewer chunks per document. Each changes recall, so you measure each on the golden set.

## Example 3. Reading a results table

| Configuration | recall@5 | MRR | p95 latency |
|---|---|---|---|
| exact, 1536 dims | 0.88 | 0.71 | 41 ms |
| HNSW, ef_search 40 | 0.86 | 0.70 | 3 ms |
| HNSW, ef_search 100 | 0.88 | 0.71 | 5 ms |
| HNSW 100 + BM25 (RRF) | 0.94 | 0.79 | 7 ms |
| same, 256 dims | 0.92 | 0.77 | 4 ms |

The numbers are an example. Read it like this: HNSW at `ef_search` 100 loses nothing against exact search here, at an eighth of the latency. Hybrid search is the largest improvement of all, larger than any index setting. Cutting to 256 dimensions costs two points of recall and saves 83% of the memory; whether that is worth it is a product decision, now made with numbers.

**Scenario.** *A colleague wants to switch to a bigger embedding model because "search is not good enough".* The table shows the biggest gain came from adding keywords, not from the model. Try the cheap change first.

## Example 4. A failure analysis

| Query | recall@5 | What the top result was | Cause | Fix |
|---|---|---|---|---|
| "NPO before surgery" | 0 | an article on surgery recovery | abbreviation never in the documents | synonyms, BM25 |
| "change my PIN" | 0 | "change my password" | near-duplicate topics; the PIN article is very short | improve the article, rerank |
| "refund for ORD-12" | 0.5 | the refunds policy | the order-specific page is not in the index at all | not a search problem: data is missing |
| "card blocked abroad" | 0 | nothing above 0.3 | the golden set points to a deleted article | fix the golden set |

**Scenario.** *Recall dropped from 0.9 to 0.8 after you added 5,000 new articles.* Do not guess. Run the golden set, list the queries that got worse, and read them. Often new near-duplicates are pushing the right article out of the top 5.

## Example 5. Changing the embedding model safely

1. Build a **new** index with the new model, next to the old one. Store `embed_model` on every row.
2. Run the golden set on both. Compare recall, MRR and the list of failed queries.
3. If the new one is better, switch the search to the new index in one change. Keep the old one for a week.
4. Delete the old index. Never mix the two in one table without the model column.

**Scenario.** *Half the vectors were re-embedded when the job crashed.* Because every row has `embed_model`, you can see exactly which ones, finish the job, and keep searching the old index until it is done.

## Example 6. Exact search in four lines of NumPy

Lesson 3 says that exact search with normalised vectors is one matrix multiplication. Here it is, with made-up vectors small enough to read.

```python
import numpy as np

# Made-up 4-number "embeddings" for five help articles. Real ones have hundreds of numbers.
titles = ["Parcel not delivered", "Change delivery address", "Refund for a damaged item",
          "Track your parcel", "Open a business account"]
docs = np.array([[0.9, 0.1, 0.0, 0.2],
                 [0.6, 0.5, 0.0, 0.1],
                 [0.2, 0.1, 0.9, 0.0],
                 [0.8, 0.0, 0.1, 0.5],
                 [0.0, 0.2, 0.1, 0.9]])
query = np.array([0.85, 0.05, 0.05, 0.3])      # "my package never came"

docs = docs / np.linalg.norm(docs, axis=1, keepdims=True)   # normalise once, when you store them
query = query / np.linalg.norm(query)
scores = docs @ query                                       # now a dot product is the cosine
for i in np.argsort(-scores)[:3]:
    print(f"{scores[i]:.3f}  {titles[i]}")
print("as float32:", docs.astype(np.float32).nbytes, "bytes for", len(docs), "vectors")
```

It prints:

```text
0.990  Parcel not delivered
0.973  Track your parcel
0.794  Change delivery address
as float32: 80 bytes for 5 vectors
```

The query shares no word with "Parcel not delivered", but its vector points almost the same way, so it comes first. Normalising once, when the vectors are stored, turns every later comparison into a plain dot product.

**Scenario.** *Your help centre has 20,000 articles.* The same `docs @ query` line compares them all in a few milliseconds on a laptop. Do not reach for an approximate index (lesson 4) before you have measured that this is too slow.

*What if* you forgot to normalise the documents? A long article with large numbers would score high for every query, because the dot product grows with length as well as direction. Top results would be "whatever is longest", and nothing would crash to warn you.

## Example 7. Two searches, one golden set

A golden set is a short list of real questions with the articles a good search must return (lesson 3). Here, two searches are scored on four questions with recall@3 and MRR, the numbers from exercise 2.

```python
golden = {                       # question -> the articles a good search must return
    "parcel never came": {"a1"},
    "send it to my office instead": {"a2"},
    "cracked screen, money back": {"a3", "a9"},
    "where is ORD-554433": {"a4"},
}
runs = {
    "vectors only": {"parcel never came": ["a1", "a4", "a2"],
                     "send it to my office instead": ["a5", "a2", "a1"],
                     "cracked screen, money back": ["a3", "a7", "a1"],
                     "where is ORD-554433": ["a1", "a6", "a2"]},
    "hybrid (RRF)": {"parcel never came": ["a1", "a4", "a2"],
                     "send it to my office instead": ["a2", "a5", "a1"],
                     "cracked screen, money back": ["a3", "a9", "a7"],
                     "where is ORD-554433": ["a4", "a1", "a6"]},
}


def recall_at_k(run, relevant, k):
    return len(set(run[:k]) & relevant) / len(relevant)


def reciprocal_rank(run, relevant):
    return next((1 / (i + 1) for i, d in enumerate(run) if d in relevant), 0.0)


for name, run in runs.items():
    r3 = sum(recall_at_k(run[q], rel, 3) for q, rel in golden.items()) / len(golden)
    mrr = sum(reciprocal_rank(run[q], rel) for q, rel in golden.items()) / len(golden)
    print(f"{name:13} recall@3 = {r3:.3f}   MRR = {mrr:.3f}")
```

It prints:

```text
vectors only  recall@3 = 0.625   MRR = 0.625
hybrid (RRF)  recall@3 = 1.000   MRR = 1.000
```

Read the failures, not only the averages. Vectors alone missed `ORD-554433` completely, an exact code that only keywords can match, and put the right answer second for the office question. Hybrid search fixed both.

**Scenario.** *A colleague says the new search "feels better".* With a golden set, the discussion takes one minute: here are the numbers, here are the questions that changed.

*What if* the golden set had only questions like "parcel never came"? Both searches would score 1.0, and you would ship vector search alone, never learning that order numbers fail. A golden set needs every kind of question that customers really ask, codes and names included.

## Example 8. Shorter vectors only work for models trained for it

Lesson 2 said that some models ("Matryoshka" embeddings) can keep only the first part of each vector. This example tries the same trick on vectors that were **not** trained for it: 2,000 random unit vectors, and 50 queries that lie near known documents.

```python
import numpy as np

rng = np.random.default_rng(42)
docs = rng.normal(size=(2000, 64))
docs /= np.linalg.norm(docs, axis=1, keepdims=True)
queries = docs[:50] + 0.3 * rng.normal(size=(50, 64))        # 50 queries near known documents


def top10(q, m):
    return set(np.argsort(-(m @ q))[:10].tolist())


def shorten(m, dims):                                      # keep the first dims numbers, normalise again
    s = m[:, :dims]
    return s / np.linalg.norm(s, axis=1, keepdims=True)


for dims in (64, 32, 16):
    d, q = shorten(docs, dims), shorten(queries, dims)
    rec = np.mean([len(top10(q[i], d) & top10(queries[i], docs)) / 10 for i in range(50)])
    print(f"{dims:2} dims: {d.astype(np.float32).nbytes // 1000:3} kB, recall@10 against full = {rec:.2f}")
```

It prints:

```text
64 dims: 512 kB, recall@10 against full = 1.00
32 dims: 256 kB, recall@10 against full = 0.21
16 dims: 128 kB, recall@10 against full = 0.08
```

Halving the memory destroyed the search: recall@10 fell from 1.00 to 0.21, because in these vectors every number carries the same amount of information. A Matryoshka model is trained to put the most important information first, so it loses far less. The lesson is the same either way: the memory column is easy to compute, the recall column must be measured.

**Scenario.** *The server is too small and someone proposes "just use 256 dimensions".* Before you agree, check the model card (does it support shorter vectors?) and run your golden set at 256 dimensions. Example 3's table shows what a good result looks like.

*What if* you shortened the vectors but forgot to normalise them again? The dot product would stop being a cosine, and long and short vectors would be ranked unfairly, exactly the bug of Example 6.

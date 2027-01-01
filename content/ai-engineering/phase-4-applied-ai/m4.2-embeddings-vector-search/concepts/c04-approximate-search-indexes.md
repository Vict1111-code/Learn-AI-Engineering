---
id: c04
title: "Approximate search: IVF, HNSW and compressed vectors"
minutes: 75
---

## In plain words

Imagine looking for a friend in a stadium of 50,000 people. Checking every seat takes all day, so you ask which section they sit in and only search there. That is the idea of an approximate index: look in a few likely places instead of everywhere. You will sometimes miss someone who sat in the wrong section, and you choose how many sections to check, trading a little accuracy for a lot of speed. Writing shorter seat numbers (compression) lets you carry more of them, as long as you check the final few carefully. **Remember: faster search misses a little, so measure how much before you choose a setting.**

## Concept

Exact search compares the query with every vector. That is fine for thousands of vectors and too slow, or too expensive, for hundreds of millions. **Approximate nearest neighbour (ANN)** indexes make search much faster by looking at only a small part of the data, and accept that they sometimes miss a true neighbour. You trade a little **recall** for a lot of **speed** and **memory**, and you choose the trade with a few settings.

Two ideas cover almost every index you will meet. **IVF** divides the space into regions and searches only the regions near the query. **HNSW** links each vector to its neighbours and walks the links towards the query. A third idea, **quantization**, shrinks each vector so that more of them fit in memory. Libraries such as FAISS, and databases such as pgvector, Qdrant, Weaviate and Milvus, are built from these parts.

## Deep dive

**IVF (inverted file index).**

1. Run k-means (Module 1.5) on your vectors to find, say, 1,000 centres, called **lists** or cells.
2. Put each vector in the list of its nearest centre.
3. To search, find the `nprobe` centres closest to the query, and compare the query only with the vectors in those lists.

With 1,000 lists and `nprobe = 10`, you look at about 1% of the data. A neighbour that sits just across the border of a list you did not open is missed; a larger `nprobe` finds it, and costs more time. `nprobe` equal to the number of lists is exact search again. A common starting point is about the square root of the number of vectors for the number of lists. The centres are learned from data, so build the index after you have enough vectors, and rebuild it when the data changes a lot.

**HNSW (hierarchical navigable small world).** Each vector becomes a node in a graph, linked to about `M` of its near neighbours. There are a few layers: the top layer has few nodes and long links, like motorways; lower layers have more nodes and shorter links, like local roads. A search starts at the top, moves greedily to whichever neighbour is closer to the query, drops a layer when it can get no closer, and at the bottom keeps a list of the `ef_search` best candidates it has seen. A larger `ef_search` means higher recall and slower search. A larger `M` means better recall and more memory. HNSW gives excellent recall at low latency and is the default in most vector databases. Its costs: building the graph is slow, it uses extra memory for the links, and deleting points is awkward.

**Quantization: smaller vectors.** A float32 number takes 4 bytes. **Scalar quantization** stores each number in 1 byte instead (4 times smaller), with a small loss. **Product quantization (PQ)** cuts each vector into, say, 64 pieces and replaces each piece with the number of the closest of 256 learned "codewords", so a 768-dimension vector becomes 64 bytes instead of 3,072. Distances become approximate. A common pattern is to search with compressed vectors, take the top 100, and **re-score** those with the full vectors.

**How to choose settings.** Do not guess. Build the index, run your golden queries (lesson 3) and also compare against exact search: "recall against exact" tells you how much the index itself loses, separate from how good the embeddings are. Then plot recall against latency for a few settings, and pick the cheapest setting that keeps recall where you need it. Exercise 3 does exactly this on an IVF index you write yourself.

## Technical example

The memory arithmetic that decides whether you need compression. Ten million vectors of 768 dimensions:

```python
n, dims = 10_000_000, 768
gb = 1e9
print(f"float32: {n * dims * 4 / gb:.1f} GB")
print(f"int8 (scalar quantization): {n * dims * 1 / gb:.1f} GB")
print(f"PQ with 64 one-byte codes: {n * 64 / gb:.2f} GB")
links = n * 2 * 32 * 4                   # HNSW with M = 32 keeps up to 2 * M neighbour ids of 4 bytes per vector at the bottom layer
print(f"HNSW links, roughly: {links / gb:.2f} GB on top")
```

It prints:

```text
float32: 30.7 GB
int8 (scalar quantization): 7.7 GB
PQ with 64 one-byte codes: 0.64 GB
HNSW links, roughly: 2.56 GB on top
```

How an IVF index trades recall for work, with a small index built with NumPy (exercise 3 builds this in plain Python):

```python
import numpy as np

rng = np.random.default_rng(1)
centres_true = rng.normal(size=(20, 16))
X = np.vstack([c + rng.normal(size=(100, 16)) for c in centres_true])      # 2,000 vectors in 20 clumps
lists = X[rng.choice(len(X), 20, replace=False)]                          # 20 lists, a crude k-means start
for _ in range(10):
    assign = np.argmin(((X[:, None, :] - lists[None]) ** 2).sum(-1), axis=1)
    lists = np.array([X[assign == j].mean(0) if (assign == j).any() else lists[j] for j in range(20)])
assign = np.argmin(((X[:, None, :] - lists[None]) ** 2).sum(-1), axis=1)

queries = X[rng.choice(len(X), 50, replace=False)] + 0.5 * rng.normal(size=(50, 16))
for nprobe in (1, 3, 20):
    found, scanned = 0, 0
    for q in queries:
        exact = np.argsort(((X - q) ** 2).sum(1))[:10]
        near_lists = np.argsort(((lists - q) ** 2).sum(1))[:nprobe]
        cand = np.flatnonzero(np.isin(assign, near_lists))
        approx = cand[np.argsort(((X[cand] - q) ** 2).sum(1))[:10]]
        found += len(set(exact) & set(approx))
        scanned += len(cand)
    print(nprobe, round(found / (10 * len(queries)), 3), round(scanned / len(queries) / len(X), 3))
```

It prints:

```text
1 0.684 0.051
3 0.928 0.159
20 1.0 1.0
```

Opening the one nearest list looks at 5% of the data and finds 68% of the true top 10: many true neighbours sit just across a border. Three lists find 93% of them while scanning 16%. Twenty lists is exact search. Your own numbers depend on the data, which is why you measure.

## Real-life scenario

A classifieds site in Accra stores 30 million listing vectors and uses HNSW with default settings. Search is fast, but sellers complain that their new listings "never show up". The team measures recall against exact search on 500 queries: 0.97 overall, but only 0.6 for listings added in the last week. Those were inserted into a graph built months ago and are poorly linked. Raising `ef_search` from 40 to 100 brings recent recall to 0.93 at 2 ms more latency, and a weekly rebuild fixes the rest.

What if they had only measured overall recall? 0.97 looks excellent, and the problem would have stayed hidden in exactly the listings the business cares about most: the new ones, from paying sellers. Measure recall for the slices that matter, not only on average.

## Common mistakes

- Using an approximate index for a dataset small enough for exact search.
- Keeping default settings without measuring recall against exact search.
- Reporting only average recall, never for important slices such as new data.
- Building IVF centres from too few vectors, then adding millions more without rebuilding.
- Forgetting that compression changes scores, and not re-scoring the top results with full vectors.
- Ignoring build time and memory for links when estimating cost.

## Check yourself

1. In IVF, what happens to recall and speed as `nprobe` grows? What is `nprobe` equal to the number of lists?
2. In HNSW, what do `M` and `ef_search` each control?
3. What if your vectors do not fit in memory? Name two ways to shrink them, and what each costs.
4. How would you measure how much recall the index loses, separately from how good the embeddings are?

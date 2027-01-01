---
id: c03
title: "Exact search, and how to measure whether search is any good"
minutes: 65
---

## In plain words

Exact search is like a librarian who checks every single book on the shelves before answering. It is slow for a giant library, but it never misses. Before you make the librarian faster, you need a fair test: a list of real questions, each with the books that should come back, so you can count how often the right book is found and how high it comes. Without that list, "it feels better" is all you have. **Remember: start with search that never misses, and measure it with a fixed set of test questions.**

## Concept

The simplest vector search is to compare the query with **every** stored vector and keep the best few. It is called exact, brute-force or flat search, and it is always right: it finds the true nearest neighbours. With normalised vectors it is one matrix multiplication, and a laptop does it for 100,000 vectors in a few milliseconds. Start here. Only move to the faster, approximate indexes of lesson 4 when you have measured that exact search is too slow.

The harder question is not "how do I search?" but "**are the results good?**" You answer it the way you evaluated models in Phase 1: with a fixed set of test queries whose right answers you know, and a few numbers that you compute every time you change anything.

## Deep dive

**Exact search with NumPy.** Put all document vectors in a matrix `D` with one row per document. For a normalised query `q`, `D @ q` gives every similarity at once. `np.argpartition` finds the top *k* without sorting everything, and then you sort only those *k*. Keep a list of document ids in the same order as the rows, so a row number turns back into a document.

**A golden set.** Write down 30 to 200 real queries (from search logs, support tickets, or by asking colleagues), and for each one the documents that a good search must return. That is your golden set, also called relevance judgments. It is small, it takes an afternoon, and it is the most valuable file in the project. Keep it in version control and never tune on the queries you test on, the same rule as a test split in Phase 1.

**The numbers.** For one query, call the documents your search returns the *run*, in order, and the right ones the *relevant* set.

- **Recall@k**: of the relevant documents, what share appears in the top *k*? "Did we find it at all?" This matters most when the results go to a model (RAG, Module 4.3), because the model can only use what it is given.
- **Precision@k**: of the top *k*, what share is relevant? "How much noise did we show?"
- **MRR** (mean reciprocal rank): 1 divided by the position of the *first* relevant result, averaged over queries. First place gives 1, second 0.5, tenth 0.1, not found 0. "How far down does a person scroll?"
- **nDCG@k**: rewards relevant results more when they are higher up, and can use grades ("perfect" = 3, "useful" = 1) instead of yes/no. The usual summary number in search research.

Compute each one per query, then average over the golden set. Always look at the queries that score 0 too: the averages say *how much* is wrong, the failures say *what*.

**Reading the failures.** Typical causes you will see: the right document is there but split badly (chunking, Module 4.3); the query uses a word the documents never use (a product code, a nickname: keyword search helps, lesson 5); two documents are near-duplicates and one hides the other; the golden set itself is wrong. Each needs a different fix, which is why you read them.

## Technical example

Exact top-k over a small matrix:

```python
import numpy as np

rng = np.random.default_rng(0)
docs = rng.normal(size=(1000, 64))
docs /= np.linalg.norm(docs, axis=1, keepdims=True)
query = docs[42] + 0.05 * rng.normal(size=64)        # a noisy copy of document 42
query /= np.linalg.norm(query)

scores = docs @ query
top = np.argpartition(-scores, 5)[:5]
top = top[np.argsort(-scores[top])]
print(top[0], round(float(scores[top[0]]), 3), len(top))
```

It prints:

```text
42 0.932 5
```

The four metrics for one query, written out by hand:

```python
import math

run = ["d7", "d3", "d9", "d1", "d4"]        # what the search returned, best first
relevant = {"d3", "d4", "d8"}               # what it should have returned

hits = [d in relevant for d in run]
recall5 = sum(hits) / len(relevant)
precision5 = sum(hits) / len(run)
rr = next((1 / (i + 1) for i, h in enumerate(hits) if h), 0.0)
dcg = sum(1 / math.log2(i + 2) for i, h in enumerate(hits) if h)
ideal = sum(1 / math.log2(i + 2) for i in range(min(len(relevant), 5)))
print(round(recall5, 3), precision5, rr, round(dcg / ideal, 3))
```

It prints:

```text
0.667 0.4 0.5 0.478
```

Two of three relevant documents were found (recall 0.667), two of five results were relevant (precision 0.4), the first hit is in second place (reciprocal rank 0.5), and nDCG says the order is about half as good as the best possible order. Exercise 2 turns this into reusable, tested functions.

## Real-life scenario

A hospital in Ibadan builds a search over its 2,000 internal procedure documents. Nurses say it "feels better" than the old keyword search, and the team is ready to ship. One of them writes a golden set of 60 queries from real questions asked at the nurses' station. Recall@5 is 0.91, which is good, but eight queries score 0. All eight use the ward's own abbreviations ("NPO", "obs"), which never appear in the documents. The team adds a small synonym list and keyword search (lesson 5), and those eight queries are fixed.

What if they had shipped on "it feels better"? The abbreviations are what nurses type when they are busy, and those are the moments when a wrong answer matters most. Without the golden set, nobody would have seen that the failures were all the same kind.

## Common mistakes

- Building an approximate index before measuring whether exact search is fast enough.
- Having no golden set, and judging search by trying a few queries by hand.
- Tuning settings on the same queries you report results on.
- Looking only at averages, and never reading the queries that failed.
- Reporting recall without saying at which *k*.
- Losing the link between matrix rows and document ids after deleting or reordering rows.

## Check yourself

1. Why is exact search a good first version, and when does it stop being one?
2. A query has 4 relevant documents and your top 10 contains 3 of them, the first at position 2. What are recall@10 and the reciprocal rank?
3. What if your recall@5 is high but MRR is low? What does a user experience?
4. Where would you get 50 real queries for a golden set in your own project?

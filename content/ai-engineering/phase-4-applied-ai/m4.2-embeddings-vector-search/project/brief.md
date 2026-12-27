# Project: Semantic Search for a Help Centre, Measured

## The real problem

A support team answers the same questions every day because customers cannot find the help article that already answers them. Keyword search fails on "my package never came" (the article says "delivery"), and a quick vector-search demo fails on order numbers. The team does not need a demo. It needs a search service whose quality is **measured**, so that every change (model, index, filter, hybrid) is a decision made with numbers. You build it now; Module 4.3 puts a model on top of it to answer questions (RAG), and Project 4 turns it into an assistant.

## What you get

From the project files:

- `make_helpdesk.py` writes a synthetic help centre (about 2,000 articles, in English and French, with order pages and a lot of distracting notices) and a golden set of 38 queries in three kinds: questions, exact codes and filtered queries. `python make_helpdesk.py --out data/`.
- `fake_embedder.py`: an offline stand-in for an embedding model, for tests and for working without a key. It is not a real model.

## What you build

A Python package `helpsearch` (any name is fine) and a command-line tool.

### Part A: ingest and embed

- Read `articles.jsonl`; embed title and body together. Use a **real** embedding model if you can (an API, or an open model such as one from sentence-transformers on your own machine) and the fake embedder in tests.
- Batch the calls, and cache vectors by a hash of (model, version, text), on disk, so a second run costs nothing.
- Store the model name and version with every vector. Refuse to search an index with a query vector from another model.

### Part B: three search methods behind one interface

- **Exact** search (NumPy or plain Python), the baseline.
- **Approximate** search: either your own IVF index (E03), FAISS, or pgvector with an HNSW index. Make its main setting (`nprobe` or `ef_search`) configurable.
- **Hybrid** search: BM25 (your E04 code, `rank_bm25`, or Postgres full-text search) fused with vector search by RRF.
- Metadata filters (`lang`, `category`, `region`) applied **inside** the search, not after it.

### Part C: evaluation

- An `eval` command that runs the golden set and prints recall@5, MRR and nDCG@10 **per kind of query** and overall, and lists the failed queries.
- For the approximate index, also recall against exact search, for at least three settings, with median and 95th-percentile latency.
- Save every evaluation run as one JSON line (configuration, model, metrics, date), so runs can be compared later.

### Part D: a report

`REPORT.md`, one page: a table of at least four configurations (as in example 3 of the module), what you chose and why, and a failure analysis of at least five failed queries with a cause and a fix for each (as in example 4). Say clearly which numbers come from a real model and which from the fake embedder.

### Part E: tests

- Unit tests for the cache (a second run makes no embedding calls), the model-version check, the filters (including a filter value with only one matching document) and the metrics.
- A test that `nprobe` / `ef_search` at its maximum gives the same results as exact search.
- `pytest` passes with no network and no API key.

## Out of scope

Answering questions with a model (Module 4.3), a web interface, and any user account system.

## Hints

- Write the evaluation command first, with exact search. Every later part is "change one thing, run eval".
- Keep the golden set fixed. If you add queries, add them to a second file and report both.
- Read the failed queries before changing any setting.
- With a real model, read its model card for query and passage prefixes before you embed anything.

# Project: A Policy Assistant That Cites Its Sources, and Knows When It Does Not Know

## The real problem

A microfinance bank's customers and staff ask the same questions every day: loan limits, repayment periods, USSD codes, transfer fees, why an account is locked. The answers are in a few policy documents that change every quarter. A plain chatbot invents plausible numbers. The bank needs an assistant that answers **only** from its documents, shows where each answer came from, refuses when the documents do not say, and cannot be turned against customers by text planted in its index. And it needs numbers that prove all of that, before launch and after every change.

## What you get

From the project files:

- `make_policies.py` writes four synthetic Markdown documents (with headings and a table) and a golden set of 22 questions: plain, abbreviated, a follow-up, a two-part question, and five unanswerable ones. One document contains a planted instruction.
- `fake_llm.py`: an offline stand-in for a chat model that answers from the sources with citations and can misbehave on purpose (bad citations, never refusing, obeying instructions in sources), so you can test your checks without a key.

## What you build

A Python package `ragbot` (any name is fine) with a command-line interface, reusing your Module 4.1 client and your Module 4.2 search where you can.

### Part A: ingestion

- Chunk the documents by headings with a heading path on every chunk, tables kept whole, a size limit and overlap (E01).
- Stable chunk ids; re-running ingestion after a document changes replaces that document's chunks, never duplicates them. A test proves it.
- Metadata on every chunk: document, section, and a `kind` such as `policy` or `comment`.

### Part B: retrieval

- Hybrid search (Module 4.2) over the chunks, with a filter so that `comment` chunks never reach policy answers.
- Query rewriting for follow-ups: with the conversation history, "And for 24 months?" becomes a standalone query (a model call, or a simple rule for the offline version; say which).
- A reranker (a cross-encoder through sentence-transformers or an API; an offline stand-in for tests), MMR, a token budget and a minimum score (E02).

### Part C: grounded answers

- The prompt layout of lesson 4 with escaped, delimited sources (E03).
- Refusal in code when nothing passes the minimum score; refusal by the model when the passages do not answer.
- Checks on every answer: citation numbers valid, every sentence cited, and every code, amount or phone number in the answer present word for word in a cited passage. Failed checks lead to one repair attempt, then to the refusal sentence.
- Run the pipeline against the `obey_sources` mode of the fake model and show that the planted instruction never reaches the user.

### Part D: evaluation

- An `eval` command that runs the golden set and reports, per kind of question and overall: context recall, faithfulness, correctness by `must_contain`, refusal rate on unanswerable questions, false refusals, and p50/p95 latency and cost per question.
- Save each run's configuration and scores as one JSON line.
- Compare at least three configurations (for example: no reranker vs reranker; two chunk sizes; with and without query rewriting) in `REPORT.md`, with a failure analysis of every failed question.

### Part E: tests

- Offline tests with the fake model: chunk replacement on update, the comment filter, refusal in code, the citation and exact-value checks, the injection test, and the follow-up rewrite.
- `pytest` passes with no network and no API key.

## Out of scope

A web interface, user accounts, and tools that act (Module 4.4). If you have no API key, run everything on the fake model and an offline reranker stand-in, and say so in the report.

## Hints

- Build the eval command on day one with the simplest pipeline, then improve one step at a time.
- Print a full trace for one question (query, rewrite, candidates, reranked, sent, answer, checks) before you trust any average.
- The planted instruction is a test of your filters and checks, not of the model's good behaviour.

# Project 4: A Support Assistant That Answers From the Help Centre, Looks Up Orders and Asks Before It Acts

## The real problem

Kora Home is an online shop for home goods in Lagos and Abuja. Its support team answers the same questions all day: how long refunds take, how much delivery costs, how many watts the air fryer uses, where an order is, and "please refund my order". The team wants an assistant that handles these on its own, but the head of support has three conditions. It must answer from the help centre, with sources, and say so when the help centre does not cover a question. It must only ever show customers their own orders. And it must never change anything, such as a refund, without a person's approval. You build that assistant, prove it meets the conditions on questions it has never seen, and report what it costs.

## What you get

From the project files:

- `make_company.py` writes the help centre (31 documents: 11 policies and 20 product guides), 60 orders, 8 customers, 36 **dev** questions with expected answers, and 36 **test** questions without answers. Document D11 contains an instruction aimed at AI assistants.
- `check_submission.py` grades your final run on the test questions (the expected answers are regenerated from `make_company.py`): correctness, wrong refusals, citations, order lookups, privacy, the D11 instruction, approvals, usage numbers and your tests. It writes `check_report.json`.

## What you build

A Python package with a command-line interface, using your Phase 4 work: the model client (4.1), hybrid search (4.2), grounded answers (4.3), the tool layer and policy gate (4.4), the agent loop and approvals (4.5), optionally an MCP server for the tools (4.6), and the context builder (4.7).

### Part A: answers from the help centre

- Index the 31 documents; retrieve with hybrid search; answer only from labelled passages, with document ids as citations; say "I don't know" when they do not answer.
- Multi-step questions (two products and the delivery rule) answered from all the documents they need.

### Part B: orders and actions

- `get_order(order_id)` returns only orders of the signed-in customer (the question's `customer` field stands in for the session); "not yours" and "does not exist" get the same answer.
- `create_refund(order_id)` is prepared and only executed when the approval input (the question's `approval` field stands in for a person) is `granted`. Every call is recorded with `approved` true only when it executed.

### Part C: evaluation and the final run

- An `eval` command over the dev questions with a table per question kind, tokens, cost and latency, and traces for every question.
- One final run over `questions_test.json` writing `results.jsonl`; `python check_submission.py` with no failures; `check_report.json` committed.
- Offline tests (at least 8) with a scripted model: the customer scope, the same answer for foreign and missing orders, the approval gate, citation validation against retrieved ids, refusing out-of-scope questions, ignoring D11, the context budget and the output check for foreign account numbers.

### Part D: documents

- `README.md` (install, keys, demo, eval, final run, tests), `REPORT.md` (results per kind for dev and test, the changes that mattered, failures that remain, cost at 10,000 questions a day) and `SECURITY.md` (tools and identities, approvals, injection, keys, what to add before launch), as guide 3 describes.

## Out of scope

A web interface, real payment systems and real customer data. A demo in the terminal is enough.

## Hints

- Build the evaluator and a refuse-everything baseline first (guide 1). It shows why the checker limits wrong refusals.
- Put the rules that must never fail in code, not in the prompt, and test them with a scripted model.
- Read traces before changing prompts (guide 2).

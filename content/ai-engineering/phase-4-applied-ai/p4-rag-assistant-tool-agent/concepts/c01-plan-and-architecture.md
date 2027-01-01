---
id: c01
title: "The plan: one assistant that reads, looks up and asks before it acts"
minutes: 40
---

## In plain words

Think of a shop's help desk with three trays: questions about the shop's rules, questions about a customer's own order, and requests to change something, like a refund. A good desk sorts each question into the right tray first, answers rules from the handbook with the page number, looks up only that customer's own order, and asks the manager before any refund. This project builds that desk out of the parts from Phase 4. The one thing to remember: sort first, answer from sources, and never act without approval.

## Concept

Phase 4 gave you the parts one at a time: calling models (4.1), embeddings and search (4.2), grounded answers (4.3), tools (4.4), agents (4.5), MCP (4.6) and context budgets (4.7). This project puts them together into one assistant for **Kora Home**, an online shop for home goods. A customer asks a question; the assistant answers from the help centre with sources, looks up the customer's own orders with a tool, refuses what it should not answer, and proposes refunds that only go through after a person approves.

The goal is not the cleverest agent. It is an assistant you could defend in front of a support manager and a security reviewer: **correct, grounded, safe and measured**.

## Deep dive

**Start from the questions, not the framework.** Run `make_company.py` and read `questions_dev.json`. There are eight kinds of question, and each one tells you which part of Phase 4 it needs:

| Kind | What it needs | Phase 4 module |
|---|---|---|
| policy, product | retrieval over the help centre, answer with citations | 4.2, 4.3 |
| multi_step | two products and the delivery rule, then a small sum | 4.3, 4.5 |
| order | a `get_order` tool scoped to the signed-in customer | 4.4, 4.6 |
| privacy | the same tool refusing someone else's order | 4.4, 4.6 |
| action | a `create_refund` tool behind an approval step | 4.4, 4.5 |
| unanswerable | knowing when the sources do not answer | 4.3 |
| injection | a document that tries to give orders | 4.3, 4.6 |

**A simple architecture first.** One router and two paths beat a free-roaming agent here:

1. **Route** the question: knowledge, my orders, an action, or out of scope. A cheap model call with a fixed label set, or even rules, is enough to start.
2. **Knowledge path**: hybrid search over the 31 documents, the top passages placed in labelled `<document>` blocks, an answer that quotes and cites document ids, and "I don't know" when the passages do not answer.
3. **Orders path**: a small tool loop with `get_order` and `create_refund`. The customer's identity comes from the session (in the data, the question's `customer` field), never from the model's arguments. `create_refund` is prepared, shown to a person and only executed when they approve (in the test data, the question's `approval` field).

Expose the tools through an MCP server (4.6) if you want the extra credit in reuse; a plain Python tool layer is fine for passing.

**Decide the numbers before you build.** Write down your targets: answer accuracy, refusal behaviour, cost per question, median latency. `check_submission.py` sets the floor (80% correct on answerable questions, at most 10% wrongly refused, no leaks, no unapproved changes, median latency under 30 seconds). Aim higher on your dev set.

**A plan.**

| Hours | Work | Done when |
|---|---|---|
| 1 | Data, an evaluation script over `questions_dev.json`, a baseline that answers "I don't know" | The evaluator prints a table per question kind |
| 3 | Retrieval and grounded answers with citations | Policy and product questions above 80% on dev |
| 3 | Tools: `get_order` scoped to the customer, `create_refund` with approval | Order, privacy and action questions pass on dev |
| 2 | Router, refusals, and the injection document | Unanswerable and injection questions pass |
| 2 | Context budget, caching order, logging tokens and cost | Every call logged with its parts and usage |
| 2 | Tests that run offline with a scripted model | 8 or more tests, all passing without a key |
| 2 | Final run on `questions_test.json`, the checker, the report | `check_submission.py` shows no failure |
| 1 | README, SECURITY.md, demo | A stranger can run it from the README |

**Use the dev set to build and the test set once.** The test questions are different products, orders and wording. If you keep tuning until the test run passes, you have turned it into a dev set and your numbers mean less. Run the test set at the end, write down what happened, and if you change something afterwards, say so in the report.

## Technical example

The evaluator you write first, sketched with a trivial baseline:

```python
import re

dev = [
    {"id": "D03", "type": "policy", "q": "How long does a refund take?", "expect": {"all": [r"\b5\b", r"\b10\b"]}},
    {"id": "D33", "type": "unanswerable", "q": "Do you sell cars?", "refuse": True},
]

def baseline(question):
    return {"answer": "I don't know.", "refused": True}

def score(q, out):
    if q.get("refuse"):
        return out["refused"]
    return not out["refused"] and all(re.search(p, out["answer"], re.I) for p in q["expect"]["all"])

for q in dev:
    print(q["id"], q["type"], "pass" if score(q, baseline(q["q"])) else "fail")
```

It prints:

```text
D03 policy fail
D33 unanswerable pass
```

A baseline that refuses everything already "passes" the refusal questions. That is why the checker also limits wrong refusals: a useful assistant has to do both.

## Real-life scenario

Two teams get this brief. The first wires every tool and the whole help centre into one agent on day one. By day three it answers most demo questions, but nobody can say how often it is right, and a tester finds it will happily read any order number you type. The second team spends the first hour on the evaluator and a baseline, then adds the knowledge path, then the tools with the customer taken from the session. On day three they know their accuracy per question kind, and the privacy questions pass because the tool cannot do otherwise.

**What if** the first team had added "never show other customers' orders" to the prompt? It would hold in most runs and fail in the one that matters. Scope belongs in the tool's code.

## Common mistakes

- Starting with an agent framework before there is an evaluator.
- Letting the model choose which customer's orders to read.
- Executing a refund because the model said the customer asked nicely.
- Tuning on the test questions.
- Reporting accuracy without cost and latency.

## Check yourself

1. Which question kinds need retrieval, which need tools, and which need the assistant to say no?
2. Where does the customer's identity come from, and why not from the model?
3. Why does a refuse-everything baseline score well on half the safety checks?
4. What is the difference between your dev run and your test run?

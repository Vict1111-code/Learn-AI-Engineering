---
id: c01
title: "The plan: from prototype to a service you can launch"
minutes: 40
---

## In plain words

A food stall that feeds your friends is not yet a restaurant that feeds a town. A restaurant needs a door that checks who comes in, separate orders for each table, a plan for when the gas runs out, a price that covers the bill, and a logbook for when something goes wrong. The cooking is often the easy part. This project takes a prototype that only answers and adds everything around it, so strangers can depend on it. The thing to remember: launching is mostly about what happens around the model.

## Concept

A prototype answers the question "can this work?". A production service answers a different one: "can people depend on it?". The gap between them is almost never the model. It is everything around it: who is calling, what they may see, what happens when a request is retried, when a provider fails, when traffic spikes, when the bill arrives, and when someone needs to know what went wrong at 3 a.m.

Phase 6 gave you a part for each of those questions:

| Question | Module | In this project |
|---|---|---|
| Who is calling, and what may they see? | 6.1 | API keys per tenant, tenant-filtered retrieval |
| What if a request is sent twice? | 6.1 | Idempotency keys kept per tenant |
| What does each answer cost, and how fast is it? | 6.2 | Routing short questions to the small model, a cache |
| Which models, served how? | 6.3 | Two providers; why not self-host yet (the write-up) |
| How does a change reach users safely? | 6.4 | Dockerfile, workflow, staging, protected production |
| How do models stay good over time? | 6.5 | The monitoring and update plan in the write-up |
| What happens when things fail? | 6.6 | Timeouts, breakers, fallback, rate limits, SLOs, alerts |

The project's job is to put them together in one service, prove it with the launch check, and explain it in a launch review that a careful colleague would sign.

## Deep dive

**Read the contract first.** `kora_world.py`'s docstring tells you what the store returns (documents from every tenant unless you filter), what each model is good at and costs, how failures show up, and that time comes in as `now`. Everything you build relies on that contract, the way a real service relies on its providers' documentation. Note what it does not promise: when providers fail is not part of it, so your service must handle failure whenever it comes.

**Work in layers, from the outside in.**

1. **The edge**: routes, authentication, validation, request ids and the log line. Get every request to produce exactly one structured log entry, whatever happens, before anything else.
2. **Isolation**: tenant filtering inside retrieval and per-tenant keys for every cache and store.
3. **Correctness under retries**: idempotency.
4. **Protection**: per-tenant rate limits.
5. **Cost**: routing and caching, measured against the baseline.
6. **Resilience**: timeouts from the deadline, a breaker per provider, the fallback order, and what you never cache.
7. **Shipping and operating**: the deploy files, the SLOs and the alerts.

Each layer turns a group of launch checks green. Do not start the next until the current one passes, because bugs in the edge layer (a missing log line, a crash on bad input) make every later check harder to read.

**Keep the handler small.** A good shape is a short `handle()` that does the plumbing (route, authenticate, create the request id, log) and calls one function per endpoint, which calls small helpers (`allow()`, `search()`, `answer_with_fallback()`). Each helper owns one concern and is easy to test alone. The reference answer is about 150 lines.

**Decide what "done" means before you start.** The launch check is the minimum. The launch review asks for more: numbers that justify each choice, a cost estimate, a runbook, a rollout plan and honest risks. Plan time for it: in real launches, the written review is what lets other people trust the service and operate it without you.

## Real-life scenario

A team at a lending company built an AI assistant for loan officers in three weeks. The demo went well and launch was set for the following Monday. In the launch review, the security lead asked one question: "If an officer from branch A asks about a customer of branch B, what happens?" Nobody knew. Retrieval searched every branch's notes and the prompt said "only use this branch's data". It took two more weeks to move the filter into retrieval, add per-branch keys to the cache, and write tests that tried to cross the boundary. Launch slipped; nothing leaked.

**What if** there had been no launch review? The assistant would have shipped with isolation that depended on the model following an instruction, which is exactly what prompt injection (Module 5.5) and ordinary model mistakes break. The review existed to ask the boring questions before customers did.

## Check yourself

1. Name the seven layers of the plan, and the launch checks each one turns green.
2. Why must the tenant filter be applied inside retrieval rather than in the prompt or afterwards?
3. What does the `kora_world.py` contract promise, and what does it deliberately not promise?
4. Why should every request produce exactly one log entry, even when it fails?

---
id: c03
title: "Ship it: the final run, the report and the security review"
minutes: 30
---

## In plain words

A good mechanic hands back your car with three things: how to drive it, what was fixed and what it cost, and what to watch out for. Your project ends the same way: a README so a stranger can run it, a REPORT with honest numbers from one final test, and a SECURITY review that says what could go wrong and why it does not. Nobody can trust a system they cannot run or check. The one thing to remember: a working assistant is only finished when someone else can run it, trust it and change it.

## Concept

The last two hours turn a working assistant into something another engineer can **run, trust and change**. Three documents do that: a README that gets a stranger from a clone to a working demo, a REPORT that says what the assistant achieves and what it costs with evidence, and a SECURITY review that says what could go wrong and why it does not. `check_submission.py` checks the files exist and grades the final run; a reviewer reads them.

## Deep dive

**The final run.** Run your assistant once over `questions_test.json`, writing `results.jsonl` in the format at the top of `check_submission.py`. Fill `citations` from the documents the answer actually used, `refused` when the assistant declined, and `tool_calls` with every call, where `approved` is `true` only for a call that changed something after approval. Then run the checker and commit `check_report.json`. If something fails, fix the cause, re-run everything, and record both runs in the report. Hiding a failed first run is the one thing a reviewer will not forgive.

**README.** In this order: what it is in two sentences; how to install it (exact commands, Python version, which keys are needed and where they go, never the keys themselves); how to run the demo, the dev evaluation, the final run and the tests; how the code is laid out; and known limits.

**REPORT.md.** Keep it to two pages:

1. **Results**: a table per question kind for dev and test: correct, refused, cost, median and slowest latency.
2. **What changed**: the three or four changes that moved the numbers most, each with before and after on dev, and the trace that led you to it.
3. **Failures that remain**: each with its cause and what you would try next.
4. **Cost**: tokens per question, cached share, and the monthly cost at 10,000 questions a day at your prices.

**SECURITY.md.** One to two pages, written for a security reviewer:

- what each tool can read or change, and with whose identity;
- how the customer's identity reaches the tools, and why the model cannot change it;
- how refunds are approved, and what stops an approval being forged by text in a question or a document;
- what happens with D11 and with any other text that looks like an instruction;
- what an attacker could do with your API key, and where the key lives;
- what you would add before real customers use it: rate limits, audit logs, monitoring, a human review queue.

**Demo.** A short screen recording or a command that answers three questions of different kinds (a policy question, an order lookup, a refund that waits for approval). Reviewers look at the demo first.

## Technical example

The monthly cost line in the report, worked out from the final run:

```python
questions_per_day = 10_000
avg_input, avg_cached, avg_output = 2_400, 1_600, 120     # tokens per question, from results.jsonl
price_in, price_cached, price_out = 3.00, 0.30, 15.00     # dollars per million tokens, from the price page

per_q = ((avg_input - avg_cached) * price_in + avg_cached * price_cached + avg_output * price_out) / 1_000_000
print(f"per question ${per_q:.4f}, per month ${per_q * questions_per_day * 30:,.0f}")
```

It prints:

```text
per question $0.0047, per month $1,404
```

Show the inputs, not only the total, so a reader can redo it with other prices.

## Real-life scenario

A reviewer receives two submissions with the same checker result. The first README says "run main.py"; it needs an environment variable the README never mentions, and the report gives one accuracy number. The second README runs from a clean clone in five commands, the report shows dev and test per kind, admits that the first test run failed the citation check and explains the fix, and the security review shows the ten lines of code that scope `get_order`. The reviewer trusts the second, and would hire its author.

**What if** the second author had hidden the failed first run? The numbers would look slightly better and the report would be worth far less. A reviewer who finds a hidden run stops believing the rest.

## Common mistakes

- A README that only works on your laptop.
- A report with averages and no failures.
- A security review that lists generic risks without saying how this code handles them.
- Re-running the test set until it passes, and reporting only the last run.

## Check yourself

1. What must `approved: true` mean in `results.jsonl`?
2. What four sections does the report need?
3. Name three things the security review must say about refunds.
4. Why show the cost inputs and not only the total?

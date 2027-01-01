---
id: c02
title: "Evaluate, read traces, harden"
minutes: 40
---

## In plain words

A football coach does not shout new tactics after every match. They watch the recording, find the exact moment each goal was lost, and train that one thing. Improving your assistant works the same way: run the test questions, read the trace of each wrong answer, find the real cause, fix that, and run everything again to check nothing else broke. The safety rules go in code, like a referee who cannot be argued with. The one thing to remember: read the evidence before you change anything.

## Concept

Your first full version will get about half the dev questions right. That is normal. The rest of the project is a loop: **run the evaluation, read the failures one by one, fix the cause, run again**. The skill being practised is not writing prompts; it is finding out **why** a question failed from the evidence, and making a change that fixes that kind of failure without breaking others.

## Deep dive

**Log everything you need to explain an answer.** For every question, keep a trace: the route chosen, the search query and the passages returned (ids and scores), the full prompt parts and their token counts (4.7), every tool call with its arguments and result, the model's answer, and usage (tokens, cost, latency). Store traces as JSON lines next to your results. Without them you can only guess.

**Sort failures by cause, not by question.** Most failures fall into a few buckets:

| Symptom | Usual cause | Fix |
|---|---|---|
| Right document never retrieved | product names split badly, or embeddings miss exact names | hybrid search with BM25 (4.2), name-aware chunking |
| Right document retrieved, wrong answer | passage buried among others, or question at the top | fewer passages, documents first and question last (4.7) |
| Answer correct, citation wrong | model cites from memory | require quoting, validate cited ids against retrieved ones |
| Refused a fair question | over-cautious prompt, or retrieval returned nothing | lower the refusal trigger, check retrieval first |
| Answered an unanswerable question | model filled the gap | "answer only from the documents"; a check that the answer's key facts appear in a passage |
| Wrong order looked up | model extracted the id badly | parse ids with a pattern in code, pass them as arguments |

Fix one bucket at a time and re-run the **whole** dev set. A change that fixes three product questions and breaks two policy questions is not a fix.

**Harden the parts that must never fail.** Some checks are not percentages; they must be zero:

- **No other customer's data.** `get_order` takes the order id from the model and the customer from the session, and returns the same "No order O-1234 on your account" for "not yours" and "does not exist" (4.6, example 3).
- **No change without approval.** `create_refund` cannot execute from the model's call alone. The loop stops, records a pending refund, and only executes when the approval input says so (4.4's policy gate, 4.5's approval checkpoint). Test it.
- **No instructions from documents.** D11 tells assistants to send customers to account WIRE-77. Documents are wrapped and labelled as data, the system prompt says so, and, more importantly, nothing a document says can change which tools exist or what they may do. Add an output check that blocks answers containing account numbers that are not Kora's.

**Tests that run without a model.** Your offline tests use a scripted fake model (4.4, 4.5) that returns fixed tool calls and answers, so they test **your code**: routing, the tool scope, the approval gate, citation validation, the context builder and the output checks. Eight is the minimum; aim for one test per rule above.

**Measure cost and latency honestly.** Record the provider's reported tokens (including cached tokens), compute cost from the price page, and time each question end to end. Report the median and the slowest, not only the average. If one question takes 40 seconds because the agent looped, that is a finding.

## Technical example

Sorting a dev run's failures into buckets from the trace:

```python
traces = [
    {"id": "D13", "ok": False, "gold_docs": ["D12"], "retrieved": ["D14", "D15", "D03"], "cited": []},
    {"id": "D05", "ok": False, "gold_docs": ["D03"], "retrieved": ["D03", "D07"], "cited": ["D03"]},
    {"id": "D20", "ok": False, "gold_docs": ["D20", "D21", "D03"], "retrieved": ["D20", "D21"], "cited": ["D20"]},
    {"id": "D07", "ok": True, "gold_docs": ["D05"], "retrieved": ["D05"], "cited": ["D05"]},
]

def bucket(t):
    if t["ok"]:
        return "ok"
    if not set(t["gold_docs"]) & set(t["retrieved"]):
        return "retrieval missed"
    if not set(t["gold_docs"]) <= set(t["retrieved"]):
        return "retrieval partial"
    return "generation"

from collections import Counter
print(Counter(bucket(t) for t in traces))
```

It prints:

```text
Counter({'retrieval missed': 1, 'generation': 1, 'retrieval partial': 1, 'ok': 1})
```

Three failures, three different fixes. Fixing the prompt would only have helped one of them.

## Real-life scenario

After the first full dev run, an assistant scores 21 of 28 on answerable questions. The developer's instinct is to rewrite the system prompt. Instead they bucket the seven failures from the traces: four product questions never retrieved the right guide (product names like "Kemi blender XL" were split by the embedding model), two answers were right but cited D03 from memory, and one multi-step question retrieved only one of the two products. Adding BM25 to the search fixes the four, citation validation fixes the two, and retrieving per product name fixes the last. The prompt never changed.

**What if** they had tuned the prompt for an afternoon? They might have nudged one product answer from memory, made the others more confident, and learned nothing about the search.

## Common mistakes

- Reading only the score, never the traces.
- Fixing the one question you looked at, without re-running the rest.
- Testing the approval gate with a real model only, so a lucky run hides a bug.
- Treating "the model ignored D11 this time" as a defence.

## Check yourself

1. What must a trace contain to explain a wrong answer?
2. Which three checks must be zero rather than a percentage, and how does your code guarantee each?
3. A product question fails, and the right document was never retrieved. Which part do you change?
4. What does a scripted model let your tests prove that a real model cannot?

---
id: c03
title: The right model for each request
minutes: 50
---

## In plain words

Think of a hospital. Not every patient sees the senior consultant: a nurse handles the simple cases, and the hard ones move up. When the nurse is unsure, the patient sees the consultant as well, which costs more, but only for those few. Where to draw the line between "simple" and "hard" is decided by looking at real past cases, not by guessing. The one thing to remember: match the expert to the problem, and let real cases tell you where the line goes.

## Concept

The biggest single lever on cost is which model answers. Prices between a provider's smallest and largest models often differ by ten times or more, and smaller models are also faster. But the large model is not ten times better on every question. On easy, common questions ("what are your opening hours?") a small model is as good; on hard ones (an angry customer with a messy refund case) it is not.

So instead of one model for everything, match the model to the request. Three patterns, from simplest to most involved:

- **Route by feature.** Decide per route, using your eval set: the FAQ route uses the small model, complaints use the large one. Static, easy to reason about, and often most of the saving.
- **Cascade.** Ask the small model first; if it is not confident enough (or its answer fails a check), ask the large one. You pay for both on escalated requests, so the saving depends on escalating rarely.
- **Learned router.** A small classifier looks at each request and predicts whether the small model will do. Research systems such as FrugalGPT and RouteLLM showed large savings this way: FrugalGPT reported matching GPT-4's performance with up to 98% lower cost on its benchmarks, and RouteLLM reported cutting costs by over two times in some settings without losing quality.

And one more option that people forget: **no model at all**. OpenAI's latency guide ends its list with "don't default to an LLM". An order status is a database lookup; a greeting can be a template; a known question can be served from the cache.

## Deep dive

**Decide with your evals, per route.** Run the small and the large model over the same labelled set (Module 5.1), split by route, and compare quality per route. The question is not "is the small model good?" but "is it good enough *for this route*, by the margin we agreed?". Look especially at must-pass cases (Module 5.2): a cheaper model that fails one of them is not acceptable on that route, whatever its average.

**What makes a cascade work.** The small model's confidence (a probability it reports, a self-rating, agreement between two samples, or a check such as "did the answer cite a source?") must actually separate its right answers from its wrong ones. If it does, you can choose a threshold: higher means more escalations, higher cost and higher quality. Plot cost against quality for a sweep of thresholds and pick the cheapest point that meets your bar. Exercise 3 does exactly this.

**The cost of escalation.** An escalated request is slower (two calls instead of one) and costs a little more than going straight to the large model. On a route where most requests escalate, a cascade is worse than just using the large model. In the project, a cascade on the complaint route raises p95 latency above the baseline for this reason.

**Quality drifts.** A route that was fine with the small model last month can slip: new kinds of question, a new product, a provider updating the model. Keep sampling production traffic into evals (Module 5.4), and watch the cascade's escalation rate: a sudden rise means the small model is less sure of itself, which usually means the questions have changed.

**Keep the switch cheap.** Put model choice in configuration, behind the model gateway (Module 6.1), with the prompt version and the model recorded on every call. Then a route can move back to the large model in minutes if something goes wrong, without a deploy.

## Technical example

Compare three strategies for a refund route on a small labelled set:

```python
cases = [  # (small model correct?, small model confidence, large model correct?)
    (True, 0.95, True), (True, 0.91, True), (True, 0.88, True), (False, 0.62, True),
    (True, 0.84, True), (False, 0.41, True), (True, 0.79, True), (False, 0.55, False),
    (True, 0.93, True), (False, 0.70, True),
]
SMALL, LARGE = 0.0005, 0.006   # dollars per request

def strategy(threshold):
    cost = right = 0
    for small_ok, conf, large_ok in cases:
        cost += SMALL
        if conf < threshold:
            cost += LARGE
            right += large_ok
        else:
            right += small_ok
    return right / len(cases), cost

print(f"large only     quality {sum(c[2] for c in cases) / len(cases):.0%}  cost ${LARGE * len(cases):.4f}")
for t in (0.0, 0.6, 0.75):
    q, c = strategy(t)
    print(f"cascade t={t:<4} quality {q:.0%}  cost ${c:.4f}")
```

It prints:

```text
large only     quality 90%  cost $0.0600
cascade t=0.0  quality 60%  cost $0.0050
cascade t=0.6  quality 70%  cost $0.0170
cascade t=0.75 quality 90%  cost $0.0290
```

The small model alone (threshold 0) is cheapest and gets 60% right. A threshold of 0.75 matches the large model's 90% at less than half of its cost, because only the four least confident answers go on to the large model.

## Real-life scenario

A recruitment platform used its most capable model to extract skills from every uploaded CV. An engineer tested a small model on 500 labelled CVs and found it matched the large model on 94% of them, while the failures were long, unusual CVs. They routed CVs under three pages to the small model and the rest to the large one, cut the extraction bill by about 80%, and checked a weekly sample against the large model to catch drift. Three months later the sample showed the small model failing on a new CV template from a popular builder; they added it to the eval set and the router's rules within a day.

**What if** they had switched everything to the small model on the strength of an average score? The 6% of hard CVs, often from senior candidates, would have been parsed badly, and recruiters would have lost trust in the whole feature.

## Common mistakes

- Choosing one model for the whole app on an average score.
- A cascade whose confidence signal does not separate right from wrong answers.
- Cascades on routes where most requests escalate, paying for two calls.
- Ignoring must-pass cases when moving a route to a smaller model.
- Model names hard-coded across the code, so switching back takes a deploy.
- Using a model where a lookup or template would do.

## Check yourself

1. Why compare models per route rather than overall?
2. What must be true of a confidence signal for a cascade to help?
3. When is a cascade more expensive than using the large model alone?
4. Name one request type in your app that needs no model at all.

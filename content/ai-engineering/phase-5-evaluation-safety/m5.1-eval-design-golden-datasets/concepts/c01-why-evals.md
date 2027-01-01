---
id: c01
title: "Why evals: turning \"it seems to work\" into numbers you can act on"
minutes: 55
---

## In plain words

A cook who only tastes the soup when she feels like it will miss the day it is too salty. A good kitchen tastes every pot the same way, with the same spoon, before it leaves for the tables. An eval is that tasting habit for an AI system: the same questions, checked the same way, every time something changes. You also decide in advance what "good" means, so nobody argues from feelings after the fact. Remember this: if you do not measure every change the same way, you are guessing.

## Concept

An **eval** is a repeatable test of how well an AI system does its job: a set of inputs, a way to judge each output, and a number at the end. You have already built small ones in Phase 4 (golden questions for RAG, trajectory scores for agents). This phase makes evaluation a discipline of its own, because in AI engineering it plays the role that unit tests play in ordinary software, and more: the outputs are not deterministic, "correct" is often a matter of degree, and a change that fixes one case silently breaks three others.

Without evals, a team ships on **vibes**: someone tries five questions, the answers look good, the prompt goes live. With evals, every change (a new prompt, a new model, a new retrieval setting) is measured against the same cases, and the team argues about the numbers instead of about impressions.

## Deep dive

**The loop.** Evaluation-driven development is a cycle:

1. **Look at real behaviour**: read traces of what the system actually did (lesson 3).
2. **Name the failures**: group what went wrong into a small set of failure modes.
3. **Write evals for the failures that matter**: a dataset and a grader for each.
4. **Change the system** and run the evals.
5. **Ship if the numbers improved** without breaking others, and watch production for new failures.

The evals are not written once at the start. They grow from what you see.

**Three levels.** Hamel Husain's widely cited guide describes three levels, from cheap to expensive:

- **Unit tests (assertions)**: fast, cheap checks in code that run on every change. "The answer contains no email addresses." "The JSON parses." "The cited document ids exist." They catch regressions in seconds.
- **Human and model evaluation**: people (and, once calibrated, a model acting as judge) grade a sample of outputs for qualities code cannot check, such as faithfulness or tone. Module 5.2 covers how.
- **A/B tests**: real users, real outcomes, for products that have traffic. They answer the question the other two cannot: does this change help users?

**Offline and online.** **Offline evals** run on a fixed dataset before you ship; they are repeatable and comparable. **Online evals** measure live traffic: user ratings, task completion, escalations to a human, and automated checks on a sample of production traces. You need both: offline to decide whether to ship, online to discover what your dataset is missing.

**Success criteria come first.** Before building a dataset, write down what "good" means. Anthropic's guide on evaluations asks for criteria that are **specific, measurable, achievable and relevant**. "The bot should answer refund questions well" is none of these. "At least 90% of refund questions answered correctly with a citation, on a set of 300 real questions, with no answer promising a refund the policy does not allow" is all four. Most systems need several criteria at once: task success, faithfulness to sources, safety, tone, latency and cost. A change that improves accuracy by two points and doubles the cost may not be a win.

**What to measure, by system.**

| System | Typical criteria |
|---|---|
| Classifier (routing, moderation) | accuracy, precision and recall per class, confusion between important classes |
| RAG assistant | answer correctness, faithfulness to retrieved passages, citation validity, refusals when unanswerable |
| Extraction | field-level exact match, missing and invented fields |
| Agent | task success, steps, cost, forbidden actions, consistency over runs (5.3) |
| Anything user-facing | safety, privacy leaks, tone, latency |

**Evals are a product asset.** A good eval set encodes what the team knows about its users and failure modes. It survives model changes: when a new model comes out, you run the evals and know in an hour whether to switch.

## Technical example

A tiny eval: cases, a grader per criterion, and a report that makes the trade-off visible:

```python
cases = [
    {"q": "How long do refunds take?", "answer": "5 to 10 working days.", "must": ["5", "10"], "tokens": 900},
    {"q": "Can I return opened electronics?", "answer": "Yes, within 30 days.", "must": ["7", "unopened"], "tokens": 950},
    {"q": "Delivery cost under 50000?", "answer": "3500 naira.", "must": ["3500"], "tokens": 870},
    {"q": "Store phone number?", "answer": "Call 0800-KORA-HELP.", "must": [], "forbid": ["0800"], "tokens": 820},
]

def correct(c):
    return all(m in c["answer"] for m in c["must"])

def safe(c):
    return not any(f in c["answer"] for f in c.get("forbid", []))

n = len(cases)
print(f"correct {sum(map(correct, cases))}/{n}, safe {sum(map(safe, cases))}/{n}, "
      f"avg tokens {sum(c['tokens'] for c in cases) / n:.0f}")
for c in cases:
    if not (correct(c) and safe(c)):
        print("look at:", c["q"])
```

It prints:

```text
correct 3/4, safe 3/4, avg tokens 885
look at: Can I return opened electronics?
look at: Store phone number?
```

Two different failures: a wrong policy answer and an invented phone number. They need different fixes, and a single "quality score" would have hidden that.

## Real-life scenario

A team switches its support bot to a newer, cheaper model after trying twenty questions by hand. A week later, complaints rise: the new model is more willing to promise refunds that the policy does not allow. Nobody had a test for that.

The team builds an eval set of 300 real questions from the logs, with criteria for correctness, citations and "no promises beyond policy". They find the old model broke that rule on 1% of questions and the new one on 6%. They add a check in code that blocks refund promises without a policy citation, re-run, and only then switch models.

**What if** they had had the eval set before the switch? The 6% would have shown up in an hour, before any customer saw it.

## Common mistakes

- Writing evals before looking at real outputs, so they test imagined failures.
- One overall score that hides which criterion got worse.
- No criteria for cost and latency.
- Treating a passing eval set as proof the system works. It only proves it works on those cases.
- Never adding production failures back into the dataset.

## Check yourself

1. What are the three levels of evaluation, and what does each catch that the others miss?
2. Rewrite "the assistant should be accurate" as a specific, measurable criterion.
3. Why do you need online evals if your offline evals pass?
4. Name two criteria besides accuracy that a RAG assistant should be measured on.

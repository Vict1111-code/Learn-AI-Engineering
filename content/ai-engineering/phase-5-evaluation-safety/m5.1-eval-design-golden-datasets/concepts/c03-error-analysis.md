---
id: c03
title: "Error analysis: reading traces until you know how your system fails"
minutes: 60
---

## In plain words

A mechanic does not fix a car by reading the manual. She drives it, listens, and writes down every strange noise in her own words. Later she groups the notes: these three are the brakes, these five are the belt. Error analysis is the same for an AI system: read real conversations, write a short note on each problem, then group the notes and count them. The biggest and most costly groups tell you what to test and fix first. Remember this: read what the system really did before you decide what to measure.

## Concept

Before writing evals, find out **how your system actually fails**. Generic metrics ("helpfulness", "coherence") are easy to compute and rarely tell you what to fix. The failures that matter are specific to your product: the assistant quotes the old refund policy, forgets the order number after a long chat, answers in English when the customer wrote in Pidgin. You only discover them by reading what the system did.

**Error analysis** is the structured way to do that reading. Hamel Husain and Shreya Shankar, who teach it widely and wrote the book *Evals for AI Engineers*, describe it as the most important activity in evals, because it tells you which evals to write.

## Deep dive

**Step 1: gather traces.** Collect around 100 recent, diverse traces: the full input, any retrieved passages and tool calls, and the output. Sample across topics and users rather than taking the first 100. If you have no users yet, generate realistic synthetic inputs (lesson 2) and run them.

**Step 2: open coding.** One person who knows the domain well (Husain calls this person a "benevolent dictator", to avoid design by committee) reads each trace and writes a short free-text note about what went wrong, like a journal: "cited the 2025 policy", "asked for the order number twice", "ignored that the customer is in Abuja". No categories yet. Two rules help:

- **Note the first failure** in each trace. Errors cascade: a bad retrieval causes a wrong answer, which causes a confused follow-up. Fixing the first usually fixes the rest.
- **Read at least 30 traces yourself** before asking a model to help, so your notes reflect your judgement, not the model's.

**Step 3: axial coding.** Group the notes into a small **failure taxonomy**: categories that are distinct and actionable, such as "outdated policy retrieved", "order id not carried across turns", "wrong language", "invented contact details". Then **count** how many traces fall into each. This step turns impressions into a ranked list. A model can help cluster the notes, but you decide the categories.

**Step 4: iterate to saturation.** Keep reading new traces and coding them. When new traces stop revealing new failure modes or changing the categories, you have reached **theoretical saturation** and can stop for now. Come back regularly: new features and new users bring new failures.

**Prioritise.** Rank failure modes by **frequency × severity**. A failure in 15% of traces that annoys users may matter less than one in 1% that gives a wrong refund amount. For each important mode, decide the cheapest effective response:

- a **fix** with no eval needed (a typo in the prompt, a bug in the retriever);
- a **code assertion** that catches it automatically (no phone numbers outside an allow-list);
- a **model-graded eval** when the failure needs judgement (5.2);
- **more data** in the golden set for that slice.

**What not to do.** Do not start from a list of generic metrics from a tool or a blog. Do not let a model do the whole analysis unreviewed: it will produce tidy, generic categories that miss your specific failures. And do not skip it because "we already have evals": a team that stops reading traces stops discovering new failures.

## Technical example

From open-coded notes to a ranked taxonomy:

```python
notes = {
    "t01": "cited 2025 refund policy", "t02": "ok", "t03": "asked for order id again",
    "t04": "cited 2025 refund policy", "t05": "answered in English to Pidgin question",
    "t06": "invented phone number", "t07": "ok", "t08": "asked for order id again",
    "t09": "cited 2025 refund policy", "t10": "ok",
}
taxonomy = {
    "outdated policy": ["2025 refund policy"],
    "lost context": ["order id again"],
    "wrong language": ["English to Pidgin"],
    "invented contact": ["invented phone"],
}
severity = {"outdated policy": 3, "lost context": 2, "wrong language": 2, "invented contact": 5}

counts = {k: sum(any(p in n for p in pats) for n in notes.values()) for k, pats in taxonomy.items()}
ranked = sorted(counts, key=lambda k: counts[k] * severity[k], reverse=True)
for k in ranked:
    print(f"{k:17} {counts[k]}/{len(notes)} traces, severity {severity[k]}, priority {counts[k] * severity[k]}")
```

It prints:

```text
outdated policy   3/10 traces, severity 3, priority 9
invented contact  1/10 traces, severity 5, priority 5
lost context      2/10 traces, severity 2, priority 4
wrong language    1/10 traces, severity 2, priority 2
```

Ten traces is far too few to stop at, but the shape of the result is typical: one frequent, fixable cause at the top (an old document in the index), and a rare, severe one that deserves a code assertion straight away.

## Real-life scenario

A team's dashboard shows a "helpfulness" score from an off-the-shelf judge at 4.1 out of 5, flat for weeks, while support tickets about the assistant keep coming. A new engineer spends a day reading 120 traces and coding them. The top failure, in 18% of traces, is that the assistant answers delivery questions for Lagos when the customer is in Abuja, because the city from the customer's profile never reaches the prompt. The helpfulness judge rated those answers well: they were fluent, polite and wrong.

Fixing the prompt builder takes an hour. The team adds a code check (the answer's city must match the profile's city) and a slice in the golden set for non-Lagos customers.

**What if** they had kept trusting the generic score? It measured how answers sounded, not whether they were right for this customer.

## Common mistakes

- Jumping to metrics before reading any traces.
- Letting a model invent the categories without review.
- Coding every downstream symptom instead of the first failure.
- Stopping after 20 traces.
- Treating error analysis as a one-time task.

## Check yourself

1. What is the difference between open coding and axial coding?
2. Why note only the first failure in a trace?
3. When do you stop reading traces?
4. A failure occurs in 1% of traces but gives customers wrong refund amounts. How do you rank it, and what is the first thing you would build for it?

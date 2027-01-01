---
id: c03
title: "Seven papers, one story, and how to write the summaries"
minutes: 45
---

## In plain words

The papers of this module are like the chapters of one family history. One paper built the house (the Transformer), the next ones made it much bigger and learned how big it should be, later ones taught it manners, and the last one made it serve many guests at once. Each chapter answers a problem that an earlier chapter left open. Reading them as one story helps you remember each one and see why it was written. Remember: for every paper, ask which earlier problem it answers and which new problem it leaves.

## Concept

The seven papers are not a random reading list. Read in order, they tell how today's language models came to be: an architecture, the discovery that size buys abilities, the rules for spending compute, the methods that make a model follow instructions, a way to get better answers by prompting, and a way to serve all of this to many users. Each summary is short, but together they are your map of the field.

## Deep dive

**The story, in order.**

| Paper | What changed | Where you met it |
|---|---|---|
| Attention Is All You Need (2017) | attention replaces recurrence | Modules 3.2 and 3.3 |
| Few-Shot Learners, GPT-3 (2020) | a large model learns tasks from examples in the prompt | Module 3.4 |
| Scaling laws (2020) with Chinchilla (2022) | how to split compute between size and data | Module 3.4 |
| InstructGPT (2022) | human feedback makes models follow instructions | Module 3.5 |
| DPO (2023) | preferences without a separate reward model and RL | Module 3.5 |
| Chain of thought (2022) | writing out steps improves reasoning at scale | Module 4.1 (prompting) |
| PagedAttention (2023) | the KV cache managed like memory pages | Module 3.6 |

**Why the two scaling papers share one summary.** They answer the same question with different answers. Kaplan and others found that with more compute you should grow the model much faster than the data. Hoffmann and others trained over 400 models, found that size and data should grow about equally, and showed it with Chinchilla. The interesting part is the disagreement, and one summary makes you explain it.

**Connections to look for while reading.**

- GPT-3 was trained on 300 billion tokens. By Chinchilla's rule it was undertrained (your E02).
- InstructGPT's 1.3 billion model was preferred over the 175 billion GPT-3. Size is not the only lever.
- DPO answers a cost and stability problem that InstructGPT's method has.
- PagedAttention exists because models and contexts grew, and the cache became the limit.

**How to write each summary.**

- **Problem:** two or three sentences. What failed before, and why it mattered.
- **Idea:** one sentence a classmate could understand, then a few sentences of how.
- **Evidence:** the main result with its baseline and at least one number with what it measures: "28.4 BLEU on WMT 2014 English to German, more than 2 BLEU above the best earlier results, ensembles included."
- **Limitation:** something the experiments do not cover, in your own words, with a reason.

Write between 150 and 450 words. Use your own words: a summary built from the abstract's sentences shows that you copied, not that you understood. Quote at most a short phrase, under 15 words, when the exact wording matters. Add a link to the arXiv page. The checker in the project files tests the form. The audit judges whether you understood.

**A last section that helps you later.** Many engineers end each summary with one line: "What I would test." For DPO, it might be: does it still beat PPO with a stronger reward model? That line turns reading into an experiment you can run.

## Technical example

GPT-3, Gopher and Chinchilla, with the papers' own sizes:

```python
for name, N, D in [("GPT-3", 175e9, 300e9), ("Gopher", 280e9, 300e9), ("Chinchilla", 70e9, 1.4e12)]:
    print(f"{name}: {6 * N * D:.2e} FLOPs, {D / N:.1f} tokens per parameter")
```

It prints:

```text
GPT-3: 3.15e+23 FLOPs, 1.7 tokens per parameter
Gopher: 5.04e+23 FLOPs, 1.1 tokens per parameter
Chinchilla: 5.88e+23 FLOPs, 20.0 tokens per parameter
```

Chinchilla used about the same compute as Gopher (the paper says the same budget; the 6·N·D rule gives about 17% more), with a quarter of the parameters and almost five times the data.

## Real-life scenario

In a job interview for an AI engineering role, the interviewer asks: "Why are recent open models trained on so many more tokens than GPT-3?" What if you had only read blog posts? You might say "more data is better". With your scaling summary you answer with the argument: Chinchilla showed that size and data should grow together, about 20 tokens per parameter for the best use of training compute. Smaller models that cost less to run are then often trained far beyond that, because their inference is cheap. That answer comes from evidence, and it shows you can read papers.

## Common mistakes

- Summarising each paper in isolation and missing the connections.
- Writing a summary of the scaling papers that describes only one of them.
- Copying sentences from the abstract.
- An Evidence section without a single number.
- A Limitation that is only "it needs a lot of compute".

## Check yourself

1. Which paper answers a problem that InstructGPT's method has, and how?
2. Why do Kaplan and Chinchilla belong in one summary?
3. What if a classmate's summary of GPT-3 has no limitation? Suggest one from the evidence.
4. Write the Idea sentence of PagedAttention in under 25 words.

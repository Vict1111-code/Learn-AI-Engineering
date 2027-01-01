---
id: c02
title: "Reading the evidence: baselines, noise and scale"
minutes: 50
---

## In plain words

When a trader at the market says "this is the best tomato in Kano", you ask: better than which tomatoes, judged by whom, and did you taste one or a whole basket? A results table makes the same kind of claim, and deserves the same questions. A number means little without what it is compared with, how it was measured, how much it would wobble if you measured again, and at what size it was tested. Remember: before you believe a result, find its baseline, its measure, its noise and its scale.

## Concept

The evidence section of a paper decides whether you believe it. A number on its own means little: 56.9% on a math test is excellent or poor depending on what it is compared with, on how many problems, by whose judgement, and at which model size. This guide gives you five questions to ask of every results table. You will use them in each summary's Evidence and Limitation sections.

## Deep dive

**1. Compared with what?** Every result needs a baseline. In the Transformer paper, the baseline is the best published translation systems of 2017, including ensembles. In InstructGPT, it is GPT-3 of the same and larger sizes. Ask whether the baseline was strong: was it tuned with as much care as the new method? A new method against a weak baseline proves little.

**2. Measured how?** Accuracy on a fixed test set, BLEU for translation, the loss on held-out text, or human preference. Each has blind spots. InstructGPT relies on preferences of about 40 contractors the authors hired. DPO measures win rates judged by GPT-4, and checks that choice with a small human study. A summary should say who or what did the judging.

**3. How much noise?** A test set of 1,319 problems cannot measure accuracy to the decimal. You computed the standard error in E03. Most papers in this list give one run per setting and no error bars. That is common for very expensive experiments, but it means small differences should not be taken seriously.

**4. At what scale?** Several of these papers are about scale. Chain of thought helps only above a certain size. Scaling laws are measured on small models and then extended to large ones. Always note the sizes that were actually measured, and how far the claim goes beyond them.

**5. Do the numbers agree with each other?** You found in E01 that the Transformer paper's parameter counts are not quite consistent with its own vocabulary. In E02, the 6·N·D rule gives 3.15·10²³ FLOPs for GPT-3, and its paper says 3.14·10²³: consistent. Such checks take minutes and tell you how carefully you can read a table.

**Relative and absolute.** "Three times better" and "39 points better" describe the same PaLM result. For results near zero, relative numbers explode: 0.4% against 2.6% is "six times worse" and also only about 30 problems out of 1,319. Report both, as you do in E03.

**Ablations.** An ablation removes one piece and measures the change. Table 3 of the Transformer paper is an ablation table: fewer heads, smaller keys, no dropout. Ablations are the best evidence that a specific idea, and not something else, caused the result.

## Technical example

The noise on the chain-of-thought results, with the exact number of problems:

```python
import math
n = 1319
for name, acc in [("PaLM 540B, standard", 17.9), ("PaLM 540B, chain of thought", 56.9), ("UL2 20B, standard", 4.1)]:
    se = 100 * math.sqrt(acc / 100 * (1 - acc / 100) / n)
    print(f"{name}: {acc}% ± {2 * se:.1f} points ({round(acc / 100 * n)} of {n} problems)")
```

It prints:

```text
PaLM 540B, standard: 17.9% ± 2.1 points (236 of 1319 problems)
PaLM 540B, chain of thought: 56.9% ± 2.7 points (751 of 1319 problems)
UL2 20B, standard: 4.1% ± 1.1 points (54 of 1319 problems)
```

The 39-point gain of PaLM is far beyond the noise. A gain of 0.3 points for UL2 is well inside it.

## Real-life scenario

A product manager forwards a blog post: "New prompting trick improves accuracy by 50%!" What if you asked the five questions? The test had 60 questions. The accuracy went from 10% to 15%: three more right answers. The baseline prompt was a single line without examples. The model was one small open model. You reply with numbers: three questions out of 60 is within the noise, and against a reasonable baseline prompt the effect may disappear. You propose testing it on your own 300 questions before anyone changes a product.

## Common mistakes

- Quoting the result without its baseline.
- Treating one run per setting as exact.
- Extending a result to model sizes the paper never measured.
- Reporting only relative improvements.
- Forgetting who judged the outputs when results are human or model preferences.

## Check yourself

1. What makes a baseline strong or weak?
2. Why is a difference of 0.3 points on GSM8K not evidence?
3. What if a paper's preference results were judged by another language model? What do you look for?
4. What is an ablation, and why is it strong evidence?

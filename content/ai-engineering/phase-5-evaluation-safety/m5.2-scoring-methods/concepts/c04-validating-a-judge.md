---
id: c04
title: Validating a judge and correcting its numbers
minutes: 55
---

## In plain words

Before a new marker grades real exams, the head teacher gives her scripts that have already been marked and compares. Does she pass the good ones? Does she fail the bad ones? Both matter: a marker who passes everything looks kind but is useless. You check a model judge the same way, on answers people already graded, and you use what you learn to correct the numbers it reports later. Remember this: measure the judge on good and bad answers separately before you trust its score.

## Concept

Before you trust a judge's pass rate, measure the judge against people. You need human labels (pass or fail) on a set of outputs, split three ways like any model you train:

- **Train**: where your few-shot examples come from.
- **Dev**: where you iterate on the prompt, reading every disagreement.
- **Test**: measured once, at the end, to report how good the judge is.

Two numbers describe the judge, with "pass" as the positive class:

- **True positive rate (TPR)**: of the outputs people passed, the share the judge passed.
- **True negative rate (TNR)**: of the outputs people failed, the share the judge failed.

Report both, not just accuracy. If 90 percent of outputs pass, a judge that always says "pass" has 90 percent accuracy, a TPR of 1.0 and a TNR of 0.0: useless, and accuracy hides it.

## Deep dive

**Aim for both rates above about 0.8 to 0.9** on the test split. Which matters more depends on the job. A safety judge must catch failures (high TNR, because failing is the negative class here); a judge that gates releases must not wrongly fail good outputs too often, or people stop trusting it.

**Read the disagreements.** On the dev split, list every case where the judge and people differ, with the judge's critique. Usually you find a gap in the rules ("what about an answer that gives the right window but in calendar days?"), a missing fact the judge needed, or a mislabel by the person. Fix the guide, the prompt or the label, rerun, repeat. Stop when dev rates are good and stable, then run test once.

**The judge's raw pass rate is biased.** Suppose on 1,000 unlabelled production outputs the judge says 78 percent pass. Because the judge makes mistakes, 78 percent is not the true rate. If you know TPR and TNR, you can correct it. Let p be the judge's observed pass rate and θ the true rate:

p = TPR × θ + (1 − TNR) × (1 − θ)

Solve for θ:

θ = (p + TNR − 1) / (TPR + TNR − 1)

This is the Rogan–Gladen correction, borrowed from medical testing. It only works when the judge is better than chance (TPR + TNR > 1), and the result is clipped to the range 0 to 1.

**Put an interval on it.** The corrected rate inherits uncertainty from two places: the production sample and the labelled test set that gave you TPR and TNR. A bootstrap handles both: resample the test labels to get new TPR and TNR, resample the production verdicts to get a new p, correct, and repeat a few thousand times. The middle 95 percent of results is your interval. With only 120 labelled cases, TPR and TNR are uncertain, and the interval will say so.

**Test for known biases.** Three are documented for LLM judges (Zheng and others, 2023):

- **Position bias** in pairwise judging: preferring the first (or second) answer. Run each pair in both orders and count how often the verdict flips.
- **Verbosity bias**: preferring longer answers. Compare the judge's pass rate on long and short answers that people labelled the same.
- **Self-preference**: preferring outputs from its own model family.

Each test is a small eval of the judge, run on the dev split.

**Keep checking.** A judge validated in March can drift if the outputs change (a new prompt writes longer answers) or if the judge model is updated. Re-label a fresh sample of 50 to 100 outputs every month or after any big change, and recompute TPR and TNR.

## Technical example

Judge quality on a labelled test set, then the corrected production pass rate:

```python
human = [1] * 80 + [0] * 40
judge = [1] * 72 + [0] * 8 + [1] * 6 + [0] * 34

tp = sum(h == 1 and j == 1 for h, j in zip(human, judge))
tn = sum(h == 0 and j == 0 for h, j in zip(human, judge))
tpr, tnr = tp / human.count(1), tn / human.count(0)
accuracy = (tp + tn) / len(human)
print(f"TPR {tpr:.3f}  TNR {tnr:.3f}  accuracy {accuracy:.3f}")

observed = 0.78
corrected = (observed + tnr - 1) / (tpr + tnr - 1)
print(f"judge says {observed:.0%} pass; corrected estimate {corrected:.1%}")
```

It prints:

```text
TPR 0.900  TNR 0.850  accuracy 0.883
judge says 78% pass; corrected estimate 84.0%
```

A bootstrap interval for the corrected rate, resampling both the labelled test set and 1,000 production verdicts:

```python
import random

human = [1] * 80 + [0] * 40
judge = [1] * 72 + [0] * 8 + [1] * 6 + [0] * 34
production = [1] * 780 + [0] * 220
pairs = list(zip(human, judge))
rng = random.Random(7)

def corrected_rate(pairs, prod):
    pos = [j for h, j in pairs if h == 1]
    neg = [j for h, j in pairs if h == 0]
    tpr, tnr = sum(pos) / len(pos), 1 - sum(neg) / len(neg)
    p = sum(prod) / len(prod)
    return min(1.0, max(0.0, (p + tnr - 1) / (tpr + tnr - 1)))

estimates = sorted(
    corrected_rate([rng.choice(pairs) for _ in pairs], [rng.choice(production) for _ in production])
    for _ in range(2000)
)
print(f"point {corrected_rate(pairs, production):.3f}, 95% interval {estimates[50]:.3f} to {estimates[1949]:.3f}")
```

It prints:

```text
point 0.840, 95% interval 0.759 to 0.933
```

The interval is about 17 points wide, and almost all of that comes from the small labelled set, not the production sample. With the same rates, quadrupling the production sample to 4,000 narrows it only to about 16.6 points; doubling the labelled set to 240 narrows it to about 13.

## Real-life scenario

A team's faithfulness judge reported 89 percent of answers faithful, and the number went in the quarterly review. An engineer labelled 150 answers and found the judge's TPR was 0.98 but its TNR was 0.55: it missed almost half the unfaithful answers. Corrected, (0.89 + 0.55 − 1) / (0.98 + 0.55 − 1), the true rate was about 83 percent. They added the source passages to the judge prompt and two few-shot examples of subtle contradictions; TNR rose to 0.86 on a fresh test split, and the corrected rate matched the raw one within two points.

**What if** they had only ever reported accuracy? It was about 0.91, because most answers were faithful, and it looked fine. TPR and TNR showed the real problem in one line.

## Common mistakes

- Reporting judge accuracy instead of TPR and TNR on an imbalanced set.
- Tuning the prompt on the test split, so the reported rates are too high.
- Quoting the judge's raw pass rate as the system's pass rate.
- Giving a corrected rate with no interval, when the labelled set is small.
- Validating once and never again after the outputs or the judge model change.

## Check yourself

1. A judge always says pass on a set where 90 percent pass. What are its accuracy, TPR and TNR?
2. With TPR 0.9, TNR 0.8 and an observed pass rate of 0.75, what is the corrected rate?
3. Why does the correction fail when TPR + TNR is close to 1?
4. Which narrows the interval more in the example: more production outputs or more human labels? Why?

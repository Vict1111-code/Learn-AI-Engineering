---
id: c02
title: "Building a golden dataset: sources, coverage, labels and size"
minutes: 70
---

## In plain words

Think of a market inspector who checks one basket of goods to judge a whole market. If the basket holds only tomatoes, she learns nothing about the rice, the fish or the stalls at the back. A golden dataset is that basket: it must hold the kinds of question real customers ask, including the rare and difficult ones, each with the right answer agreed by the people who label it. It must also be big enough that one lucky answer does not change the result. Remember this: a test set is only as good as the questions in it.

## Concept

A **golden dataset** is the set of inputs, each with what a correct output looks like, that your evals run on. It is the most valuable and most neglected part of an eval. A clever grader on a poor dataset measures the wrong thing precisely. A good dataset has four qualities:

1. **Representative**: it looks like what users really send, in topic, length, language and messiness.
2. **Covering**: it includes the important **slices** (kinds of input) and the hard cases, not just the common ones.
3. **Correctly labelled**: the expected answers are right, and the people who wrote them agree on what "right" means.
4. **Big enough**: the numbers it produces are precise enough to tell a real improvement from noise.

## Deep dive

**Where examples come from.**

- **Production logs** are the best source: real questions in real words. Sample them across time, users and channels, and remove personal data before anyone labels them (Module 5.4).
- **Domain experts** write cases for situations that are rare but important: a refund in a currency the shop does not use, a question about a product recall.
- **Synthetic data** fills gaps when you have no users yet, or too few examples of a slice. Generate it deliberately: list the **dimensions** that matter (topic, customer type, language, difficulty, adversarial or not), combine them, and have a model write inputs for each combination. Then read them: synthetic inputs are often too clean and too polite. Mark them as synthetic so you can report results with and without them.

**Slices.** Report results per slice, not only overall. Typical slices: topic (refunds, delivery, products), input kind (short, long, misspelt, Nigerian Pidgin, mixed languages), user type (new, returning), and risk (questions about money, health or personal data). A system at 92% overall can be at 60% on refunds in Pidgin, and that slice may be where your most frustrated customers are.

**Hard and adversarial cases.** Include on purpose: questions the sources cannot answer, ambiguous questions, very long inputs, inputs with instructions in them (Module 4.3's injection), out-of-scope requests and requests for things the system must refuse. Anthropic's guide on evaluation design lists exactly these edge cases. They are rare in logs and common in incidents.

**Labelling guidelines.** Before anyone labels, write a short guide: what counts as correct, partially correct and wrong, with examples of each, and what to do when unsure. "Correct" for a refund answer might be "states the 5 to 10 working day window and the payment method; does not promise a date". Without a guide, two labellers mean different things by the same label, and your metric measures their disagreement.

**Measure agreement.** Have two people label the same 50 to 100 cases independently and compare. Raw agreement overstates it, because two people who both say "pass" 90% of the time will agree often by chance. **Cohen's kappa** corrects for that:

`kappa = (observed agreement - agreement expected by chance) / (1 - agreement expected by chance)`

Roughly: above 0.8 is strong, 0.6 to 0.8 is good, below 0.4 means your guideline is not working. Low agreement is information: read the cases where labellers disagree and fix the guideline, or accept that the case is genuinely ambiguous and mark it so. Expect the criteria to move as you label; research by Shankar and others calls this **criteria drift**: grading outputs changes what people think the criteria should be. Plan a second pass.

**How big?** A pass rate from `n` cases is an estimate with uncertainty. A useful rule of thumb: the 95% interval around a pass rate `p` is about `p ± 2 × sqrt(p × (1 - p) / n)`. At `p = 0.9`, 100 cases gives about ± 6 points and 400 cases about ± 3. For small `n` or rates near 0 or 1, use the **Wilson interval**, which behaves better. The practical consequences:

- 20 hand-picked cases can show that something is badly broken, but cannot show that a change helped by 3 points.
- Report the interval with the number: "90% (83% to 95%) on 100 cases".
- More cases of the right kind beat perfect labels on a few; Anthropic's guide says to prefer volume with automated grading over a handful of hand-graded cases.

## Technical example

Agreement between two labellers, and the Wilson interval for pass rates at three dataset sizes:

```python
import math

a = ["pass", "pass", "fail", "pass", "fail", "pass", "pass", "fail", "pass", "pass"]
b = ["pass", "fail", "fail", "pass", "fail", "pass", "pass", "pass", "pass", "pass"]
n = len(a)
observed = sum(x == y for x, y in zip(a, b)) / n
chance = sum((a.count(l) / n) * (b.count(l) / n) for l in set(a) | set(b))
print(f"agreement {observed:.2f}, by chance {chance:.2f}, kappa {(observed - chance) / (1 - chance):.2f}")

def wilson(k, n, z=1.96):
    p = k / n
    centre = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - half) / (1 + z * z / n), (centre + half) / (1 + z * z / n)

for k, total in [(18, 20), (90, 100), (270, 300)]:
    lo, hi = wilson(k, total)
    print(f"{k}/{total} = {k / total:.0%}, 95% interval {lo:.1%} to {hi:.1%}")
```

It prints:

```text
agreement 0.80, by chance 0.58, kappa 0.52
18/20 = 90%, 95% interval 69.9% to 97.2%
90/100 = 90%, 95% interval 82.6% to 94.5%
270/300 = 90%, 95% interval 86.1% to 92.9%
```

The labellers agree on 8 of 10, which sounds fine, but a kappa of 0.52 says the guideline needs work. And "90%" on 20 cases could be anything from 70% to 97%.

## Real-life scenario

A team builds 50 eval cases from the questions its developers thought of. Their system scores 94%. In production, users write in a mix of English and Pidgin, paste whole order emails, and ask about things the help centre does not cover. Satisfaction is poor.

They rebuild the dataset: 400 questions sampled from a month of logs, stratified by topic and language, plus 60 written by the support team for rare, risky situations, with a two-page labelling guide. Two support agents label 100 together first; kappa is 0.55, so they rewrite the guide around the twelve disagreements and reach 0.81. On the new set, the system scores 78% overall and 61% on Pidgin questions. That number hurts, and it is the first true one they have had.

**What if** they had kept the 50 developer questions? Every improvement would have been measured on questions no user asks.

## Common mistakes

- Datasets written by the developers who built the system.
- Only easy, common cases; no slices.
- No labelling guide, or a guide nobody tested for agreement.
- Reporting "94%" with no interval and no dataset size.
- Mixing synthetic and real cases without marking them.

## Check yourself

1. Name three sources of eval cases and one risk of each.
2. Why is raw agreement between labellers misleading, and what does kappa correct?
3. About how many cases do you need to measure a 90% pass rate to within ± 3 points?
4. Give four slices you would report for a support assistant in Nigeria.

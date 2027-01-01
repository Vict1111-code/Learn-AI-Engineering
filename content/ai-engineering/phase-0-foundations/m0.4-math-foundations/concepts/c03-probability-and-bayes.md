---
id: c03
title: Probability, Bayes' rule and maximum likelihood
minutes: 55
---

## In plain words

A rumour that fuel will cost more tomorrow means more from the depot manager than from a stranger at the bus park. Bayes' rule is the careful way to mix what you believed before with how much the new evidence deserves to be trusted. When something is rare, even a good alarm that rings is often a false alarm, because there are so many ordinary cases it can be wrong about. Maximum likelihood is choosing the explanation that makes what you actually saw the least surprising. The one thing to remember: always ask how common the thing was before the evidence arrived.

## Concept

**Probability** measures how likely an event is, between 0 (impossible) and 1 (certain). Two ideas carry most of the weight in AI. **Conditional probability** `P(A | B)` is the chance of A given that B happened. **Bayes' rule** turns it around: it tells you how to update a belief when you see evidence. **Maximum likelihood** is the principle behind most training: choose the parameters that make the data you actually saw as probable as possible.

## Deep dive

**Bayes' rule.** `P(H | E) = P(E | H) · P(H) / P(E)`. H is a hypothesis (this transaction is fraud) and E is evidence (the filter flagged it). `P(H)` is the **prior**: how likely H was before the evidence. `P(E | H)` is the **likelihood** (the filter's sensitivity). `P(E)` is the total probability of seeing that evidence, found by adding up both cases: `P(E | H)·P(H) + P(E | not H)·P(not H)`.

**Why the prior matters (base rates).** Suppose fraud affects 0.5% of transactions, the filter flags 90% of real fraud, and wrongly flags 1% of honest transactions. Out of 100,000 transactions, 500 are fraud and about 450 of them are flagged. Of the 99,500 honest ones, about 995 are flagged. So a flagged transaction is truly fraud only about 450 / (450 + 995) ≈ 31% of the time. The filter looks "90% accurate" but most flags are false alarms because fraud is rare. Ignoring the base rate is one of the most common reasoning mistakes, in medicine, security and AI evaluation alike. Exercise E03 computes this.

**Updating repeatedly.** Today's posterior becomes tomorrow's prior. Two independent flags raise your belief more than one. A clean result lowers it.

**Likelihood.** For a coin with unknown heads probability `p`, the probability of observing 7 heads in 10 flips is `C(10,7) p⁷ (1-p)³`, viewed as a function of `p`. That function is the **likelihood**. **Maximum likelihood estimation (MLE)** picks the `p` that maximises it. Taking logs (products become sums) and differentiating gives `p̂ = heads / flips`: the sample fraction. Using the chain rule and derivatives from concept 2, you can derive this yourself.

**Gaussian MLE.** If data are modelled as bell-curve distributed, the MLE of the mean is the sample mean, and the MLE of the variance is the average squared deviation, dividing by `n` (not `n - 1`, which corrects bias in small samples). Know which one you are using; NumPy's `std` divides by `n` by default.

**Why this matters for AI.** Training a language model minimises *cross-entropy*, which is exactly the negative log-likelihood of the training text. "Train the model" and "do maximum likelihood" are the same sentence.

## Technical example

```python
def posterior(prior, sensitivity, false_positive_rate):
    evidence = sensitivity * prior + false_positive_rate * (1 - prior)
    return sensitivity * prior / evidence

print(posterior(0.005, 0.90, 0.01))     # about 0.31, not 0.90

flips = [1, 0, 1, 1, 0, 1, 1]           # 1 = heads
p_hat = sum(flips) / len(flips)         # MLE of heads probability
```

## Real-life scenario

A hospital in a rural area screens for a disease that affects 1 in 1,000 people with a test that is 99% sensitive and has a 5% false-positive rate. A health worker tells a patient "the test says you have it, and the test is 99% accurate". The patient is terrified, but the real chance is about 2%: of 1,000 people, 1 truly has it, and about 50 healthy people also test positive. A sensible follow-up test, not panic, is the right response.

*What if the same test is used only on people with strong symptoms, where the prior is 30%?* The same positive result now means a much higher chance. The test did not change; the prior did. That is why context decides how to read a score, including the confidence scores your AI systems will output.

## Common mistakes

- Treating `P(A | B)` and `P(B | A)` as the same thing.
- Ignoring the base rate.
- Dividing by `n - 1` when you meant the MLE, or the reverse, without knowing it.
- Multiplying many small probabilities (underflow) instead of adding logs.

## Check yourself

1. In the fraud example, what does the posterior become if the prior is 5% instead of 0.5%?
2. Why is "90% accurate" a misleading description of the filter?
3. Derive the MLE for a coin from `L(p) = p^h (1-p)^t`.
4. Why do we work with log-likelihood?

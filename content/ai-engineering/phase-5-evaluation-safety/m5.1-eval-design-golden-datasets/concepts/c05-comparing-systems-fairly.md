---
id: c05
title: "Comparing two systems fairly: paired tests, intervals and repeated runs"
minutes: 60
---

## In plain words

Two bus drivers each took the Lagos to Ibadan road once, and one arrived ten minutes earlier. That does not prove he is faster: the traffic was different. To compare them fairly, you send both on the same days, at the same hours, many times, and compare each day's pair. Comparing two AI systems works the same way: run both on the same cases, count the cases one fixed and the other broke, and ask whether the gap is bigger than luck would give. Remember this: compare on the same cases, and ask how much of the gap could be chance.

## Concept

Most eval questions are comparisons: is the new prompt better than the old one? Should we switch to the cheaper model? Is retrieval with re-ranking worth its latency? Two numbers, 80% and 85%, look like an answer, but on a few hundred cases a 5-point gap can come from chance, and LLM outputs vary from run to run even with the same inputs. This lesson gives you the few statistical tools that answer "is this difference real?" without a statistics degree. Evan Miller's paper "Adding Error Bars to Evals" makes the same case: treat evals as experiments.

## Deep dive

**Compare on the same cases (paired).** Always run both systems on the **same** dataset version. Then the comparison is **paired**: for each case you know whether A passed and whether B passed. Cases where both pass or both fail say nothing about which is better. All the information is in the **discordant** cases: B fixed it (A failed, B passed) or B broke it (A passed, B failed). Pairing removes the noise of "some questions are just hard", which makes a paired comparison much more sensitive than comparing two separate pass rates.

**McNemar's test.** If B were no better than A, a discordant case would be equally likely to go either way, like a fair coin. With `b` cases fixed and `c` cases broken, the exact test asks how surprising a split this uneven is for a fair coin over `b + c` flips. A small p-value (say below 0.05) means the difference is unlikely to be chance. Always look at `b` and `c` themselves too: "fixed 18, broke 8" tells you there are 8 regressions to read, whatever the p-value says.

**Bootstrap intervals.** To put an interval on the **difference** in pass rate, resample the cases with replacement many times (2,000 is plenty), compute B minus A each time, and take the 2.5th and 97.5th percentiles. Resample **cases**, keeping each case's A and B results together, so the pairing is kept. If the interval is entirely above zero, B is better on this kind of data. Fix the random seed so the report can be reproduced.

**Questions come in clusters.** If your dataset has groups of related cases (five questions about the same document, three paraphrases of one question), the cases are not independent and your intervals are too narrow. Miller's paper recommends clustered standard errors; a simpler approach is to resample whole groups in the bootstrap.

**Non-determinism: run more than once.** With temperature above zero (and sometimes even at zero), the same system gives different outputs on reruns. Run each case several times (3 to 5), and either average the per-case pass rate or treat each run as a separate observation clustered by case. Report how often a case flips between runs: a case that passes 2 runs out of 5 is a reliability problem in itself (Module 5.3 returns to this with pass@k).

**Decide the threshold before you look.** Write down in advance what would make you switch: "B must be at least 3 points better with a bootstrap interval above zero, and no worse on the safety slice". Deciding after seeing the numbers invites seeing what you hoped to see. And if you test 20 slices, about one will look significant by chance at the 0.05 level; be wary of a single surprising slice.

**Practical significance.** A difference can be real and still not matter: 0.5 points more accuracy for twice the cost is usually a bad trade. Report the difference, its interval and the cost and latency change together.

## Technical example

Two systems on the same 200 cases: A passes 160, B passes 170. B fixed 18 and broke 8. Is that real?

```python
import math, random

def mcnemar_exact(fixed, broke):
    n, k = fixed + broke, min(fixed, broke)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)

a = [1] * 160 + [0] * 40
b = a[:]
for i in range(160, 178):        # 18 cases A failed and B passed
    b[i] = 1
for i in range(8):               # 8 cases A passed and B failed
    b[i] = 0
print(f"A {sum(a) / 200:.0%}, B {sum(b) / 200:.0%}, McNemar p = {mcnemar_exact(18, 8):.3f}")

rng = random.Random(0)
diffs = sorted(sum(b[i] - a[i] for i in [rng.randrange(200) for _ in range(200)]) / 200 for _ in range(2000))
print(f"B - A: 95% bootstrap interval {diffs[50]:+.3f} to {diffs[1949]:+.3f}, B ahead in {sum(d > 0 for d in diffs) / 2000:.0%} of resamples")
```

It prints:

```text
A 80%, B 85%, McNemar p = 0.076
B - A: 95% bootstrap interval +0.000 to +0.095, B ahead in 97% of resamples
```

B looks 5 points better, but the test cannot rule out chance at the usual 0.05 level, and the interval touches zero. Before switching, read the 8 broken cases, and if they are acceptable, add cases or run again to tighten the estimate.

## Real-life scenario

A team compares two retrieval settings. Setting B scores 86% and A 83% on 300 questions, and the team is ready to ship. Someone runs the paired analysis: B fixed 21 cases and broke 12, McNemar p is about 0.16, and the bootstrap interval for the difference runs from about -1 to +7 points. Reading the 12 broken cases shows that B fails on short product-name queries, a slice that matters for the shop.

They keep A for product-name queries, use B for everything else (a routing change), and re-run: the combined system fixes 21 and breaks 2.

**What if** they had shipped B on the 3-point headline? They would have traded 12 regressions on an important slice for a gain that might not have been real.

## Common mistakes

- Comparing systems evaluated on different dataset versions.
- Comparing two pass rates without pairing.
- One run per case with a non-deterministic system.
- Choosing the threshold after seeing the results.
- Reporting a significant difference without its cost and the cases it broke.

## Check yourself

1. Why do only the discordant cases matter in a paired comparison?
2. B fixes 9 cases and breaks 4. Run the exact McNemar test by hand or in code. Is it convincing?
3. How should the bootstrap resample when cases come in groups of paraphrases?
4. Write a switching rule for a model change before you see any results.

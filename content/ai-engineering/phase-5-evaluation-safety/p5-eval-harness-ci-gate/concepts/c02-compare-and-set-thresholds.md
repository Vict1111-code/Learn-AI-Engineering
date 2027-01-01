---
id: c02
title: Comparing versions and choosing thresholds
minutes: 50
---

## In plain words

Two class averages of 64 and 65 percent say little until you look at the pupils. Maybe the new teacher helped ten pupils and lost nine others, or did well in maths and badly in English. Comparing two versions of an assistant works the same way: look case by case at what got fixed and what broke, look at each kind of question separately, and set limits that are simple to explain. Every limit has cases it cannot see, so know them. Remember this: look at what changed case by case, not only at the total.

## Concept

Two pass rates, 86.9 and 86.2 percent, tell you little on their own. Is the candidate worse, or is that difference noise? Did it fix some cases and break others? Which kinds of case moved? A good gate answers these with three tools:

- **Paired, case-by-case comparison**: on each case, did the result go from pass to fail (broken), fail to pass (fixed), or stay the same?
- **Slices**: pass rates per kind of case, so a big drop in one kind is not hidden by gains in others.
- **Thresholds with known blind spots**: rules that are simple to explain, plus an understanding of what changes they would miss.

## Deep dive

**Pair the results.** Because baseline and candidate run on the same cases, compare them case by case. Cases where both pass or both fail tell you nothing about the change. Only the **discordant** cases matter: fixed (b) and broken (c). The overall change is (b − c) divided by the number of cases. Two changes with the same overall difference can be very different: +2 −0 is a clean improvement; +20 −18 is a reshuffle that deserves a close look.

**Is it noise? McNemar's test.** If the change made no real difference, each discordant case would be equally likely to fall either way, like a coin toss. The exact McNemar test asks how surprising the observed split is under that assumption: with b + c discordant cases, the chance of a split at least as lopsided as the one you saw. A small p-value (below 0.05, say) means the difference is probably real. With small numbers it is honest about uncertainty: 1 fixed against 8 broken is fairly convincing; 2 against 4 is not.

**Why the project still uses thresholds.** Significance tests answer "is there a difference?", not "does the difference matter?". A gate needs both kinds of rule, and teams find thresholds easier to agree on and explain. A common pattern: fail on a threshold, and print the paired counts and p-value in the report so reviewers can tell a real regression from a borderline one.

**Slices and their size.** A slice of 40 cases moves in steps of 2.5 points per case. A 5-point slice rule therefore fails when the net loss is 3 cases or more, and lets a net loss of 2 through. That is a deliberate trade-off: tighter rules on small slices fail good changes by chance. If a slice matters a lot (refunds, safety), grow it to 100 or more cases instead of tightening the rule.

**Rounding is part of the rule.** In floating point, 0.875 − 0.825 is 0.05000000000000004, which is "more than 0.05". Round differences (for example to 4 decimal places) before comparing, and write the rule's boundary down ("a drop of exactly 5 points passes").

**Repeated runs.** If the system is not deterministic, run each case several times (Module 5.3) and score on the share of runs that pass, or require all runs to pass for must-pass cases. Otherwise the gate can flip on the same code.

**Adding a judge.** For criteria that phrases cannot capture (tone, faithfulness), add a validated LLM judge (Module 5.2) as one more scorer, with cached verdicts so the gate stays cheap and repeatable, and report its pass rates corrected for its known error rates.

## Technical example

Paired counts and an exact McNemar test for three candidates against the same baseline:

```python
from math import comb

def mcnemar_p(fixed, broken):
    n, k = fixed + broken, min(fixed, broken)
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)

candidates = {"clean improvement": (4, 2), "big reshuffle": (20, 18), "real regression": (1, 8)}
for name, (fixed, broken) in candidates.items():
    change = (fixed - broken) / 160
    print(f"{name:18} fixed {fixed:2}  broken {broken:2}  change {change:+.1%}  p = {mcnemar_p(fixed, broken):.3f}")
```

It prints:

```text
clean improvement  fixed  4  broken  2  change +1.2%  p = 0.688
big reshuffle      fixed 20  broken 18  change +1.2%  p = 0.871
real regression    fixed  1  broken  8  change -4.4%  p = 0.039
```

The reshuffle moves the average exactly as much as the clean improvement, but 38 cases changed: read them before shipping. Neither improvement is statistically significant with 160 cases, which is normal for small, real gains, and why a gate blocks regressions rather than demanding proof of improvement. The regression is unlikely to be chance.

## Real-life scenario

A travel company's gate used one rule: overall pass rate may not fall by more than 1 point. It blocked a good model upgrade three times in a month, each time by 1.2 or 1.5 points, and each time a person overrode it, until nobody took the gate seriously. When they printed paired counts, the "regressions" were splits like 6 fixed and 8 broken, with p-values around 0.8: noise. They loosened the overall rule to 2 points, added a McNemar p-value to the report, and grew their small "visa" slice from 25 to 120 cases so its rule could be strict. Overrides stopped, and the next real regression (2 fixed, 11 broken) was blocked without debate.

**What if** they had kept the 1-point rule and the habit of overriding it? The gate would have been ignored on the day it mattered.

## Check yourself

1. Two candidates both improve the pass rate by 1 point. One fixed 2 and broke 0, the other fixed 30 and broke 28. How do you treat them?
2. With 40 cases in a slice, what is the smallest drop a 5-point rule can catch?
3. Why round differences before comparing with a threshold?
4. What does McNemar's test use, and what does it ignore?

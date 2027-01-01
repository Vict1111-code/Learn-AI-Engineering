# Worked examples: a report, a model card, and two decisions

Examples 1 and 2 show what "one page, answer first" looks like. They come from a **different, invented** case (late parcels), so you can see the shape without copying the content. All their numbers are made up for illustration. Examples 3 and 4 are two decisions from this project, on synthetic numbers, small enough to run here.

## Example 1. The report

> **Recommendation.** Call the 80 customers with the highest risk of a late parcel each morning. We expect about 52 of those parcels to be late, against 41 with the current rule ("everything over 300 km").
>
> **How sure are we?** Over the last two months, which the model had never seen, it found between 6 and 16 more late parcels per day than the rule. It was better in 8 weeks out of 9.
>
> **What drives the risk.** Rain at the destination, a driver's first month, and parcels accepted after 4 p.m. Distance matters less than we thought.
>
> **Where it fails.** In Enugu, which opened in October, it is no better than guessing. Keep the old rule there until January.
>
> **What we found in the data.** Two depots record delivery times in different time zones. We corrected it, but it should be fixed in the scanner software.
>
> **Next step.** Try it in two cities for four weeks. Call half of the listed customers, chosen at random, and compare complaints. Stop if calls take the team more than two hours a day.

**Why it works.** The first two sentences are enough to decide. Every claim has a comparison. It names a failure and gives a workaround, and it says how to find out whether the *calls* help, which the data cannot tell.

## Example 2. The model card

> **Purpose.** Rank tomorrow's parcels by risk of late delivery, to choose which customers to call.
> **Do not use it for** rating drivers, setting prices or refusing parcels. It was not tested for these, and it uses driver history.
>
> **Data.** 61,000 parcels, January to October. Validation: September and October. Test: November and December, used once. Known gap: no parcels from Enugu before October.
>
> **Features.** Distance, promised hours, rain forecast, driver's tenure and past late rate (out of fold, smoothed), acceptance hour, depot. **Left out:** `complaint_calls`, because it is only known after delivery.
>
> **Scores on the test months.** Average precision 0.48 (0.44 to 0.52), rule 0.37. By depot: Lagos 0.52, Kano 0.47, Enugu 0.21.
>
> **Limits.** Trained on one rainy season. A driver's first ten parcels are scored close to the average.
>
> **Retraining.** Monthly, with `python train.py`. The data checks must pass first. If average precision falls below 0.42 on the newest month, stop and investigate.

## Example 3. Are all 150 visits worth making?

A small branch has 600 customers and, this month, the agents could still make 150 visits there. The model ranks the customers by risk. With the company's numbers, a visit is worth `risk × 0.35 × 18,000 − 2,000` naira, so it pays for itself above a risk of about 0.317 (guide 1).

```python
import numpy as np

rng = np.random.default_rng(3)
risk = np.sort(rng.beta(1.5, 6, 600))[::-1][:150]   # the 150 highest risks of 600 customers
value = risk * 0.35 * 18_000 - 2_000          # expected naira from visiting each one
total = np.cumsum(value)
best = int(np.argmax(total)) + 1
print(f"visiting all 150: {total[-1]:>9,.0f} naira expected")
print(f"visiting the top {best}: {total[best - 1]:>9,.0f} naira expected")
print(f"customers below the break-even risk of 0.317: {(risk < 2_000 / 6_300).sum()}")
```

It prints:

```text
visiting all 150:    56,983 naira expected
visiting the top 97:    64,978 naira expected
customers below the break-even risk of 0.317: 53
```

Visiting all 150 is expected to bring ₦56,983. Visiting only the 97 highest risks brings ₦64,978, because 53 of the 150 are below the break-even risk, and each of those visits costs more than it is expected to save. This is step 7 of the brief, "say whether all 150 visits are worth making". It needs risks that are real probabilities, so check the calibration (module 1.4) before you trust the cut.

**Scenario.** The field manager says: "We pay the agents anyway, so use all 150 visits." *What if the visits are not free, because an agent's day could go to sales instead?* Then the 53 low-risk visits lose money, and the report should say so, with the number.

## Example 4. Stop when the gain is smaller than the noise

Three scores for 2,000 synthetic customers: the company's rule, a logistic regression (model A) and a bigger model (model B). Resample the customers 300 times and look at the difference in average precision each time.

```python
import numpy as np

def average_precision(score, y):
    order = np.argsort(-score, kind="stable")
    hits = y[order]
    precision_at = np.cumsum(hits) / np.arange(1, len(y) + 1)
    return float((precision_at * hits).sum() / hits.sum())

rng = np.random.default_rng(0)
n = 2000
true_risk = rng.beta(2, 6, n)
y = (rng.random(n) < true_risk).astype(int)
rule = true_risk + rng.normal(0, 0.2, n)         # the company's rule: good, but noisy
model_a = true_risk + rng.normal(0, 0.08, n)     # a logistic regression
model_b = true_risk + rng.normal(0, 0.077, n)    # a bigger model, slightly better

diffs = {"model A - rule": [], "model B - model A": []}
for _ in range(300):
    idx = rng.integers(0, n, n)                   # resample customers
    a, b, r = (average_precision(s[idx], y[idx]) for s in (model_a, model_b, rule))
    diffs["model A - rule"].append(a - r)
    diffs["model B - model A"].append(b - a)
for name, d in diffs.items():
    lo, hi = np.percentile(d, [5, 95])
    print(f"{name:<18} gain {np.mean(d):+.3f}   90% interval {lo:+.3f} to {hi:+.3f}")
```

It prints:

```text
model A - rule     gain +0.058   90% interval +0.027 to +0.090
model B - model A  gain +0.021   90% interval -0.001 to +0.041
```

Model A beats the rule by 0.058, and the whole 90% interval is above zero: a real gain. Model B beats model A by 0.021 on average, but its interval reaches below zero, so on some resamples it is worse. By the rule of guide 1, you take model A, the simpler model that is not clearly worse, and stop. In the project, resample **customers**, not rows, because the same customer appears in several months.

**Scenario.** On the last evening you find that a boosted model is 0.02 better on validation. *What if you ship it anyway?* You take on a harder model to explain, retrain and monitor, for a gain that one new month of data could erase. Write the interval in the report and keep the logistic regression.

## What if you wrote these first?

Try it. Create both files with the headings on day one and fill in what you know. The empty lines are your remaining work, and they usually point to something more useful than another model.

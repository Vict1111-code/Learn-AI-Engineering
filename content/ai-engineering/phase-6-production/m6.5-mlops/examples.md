# Worked examples: MLOps

## Example 1. What a run must record

| Recorded | Without it |
|---|---|
| Parameters | You know the score, not the settings that produced it |
| Data fingerprint | You cannot tell whether two models saw the same data |
| Code version | Rerunning today's code may not give last month's model |
| Seed and library versions | Two runs of "the same" setup give different results |
| Metrics on named datasets | "0.86" means nothing without "on which data" |

**Scenario.** *"We'll just keep the best model file."* A file alone answers none of the questions in an incident review. A run record answers all of them for a few lines of logging.

## Example 2. Same data, different order

```python
import hashlib, json

def fingerprint(rows):
    return hashlib.sha256("\n".join(sorted(json.dumps(r, sort_keys=True) for r in rows)).encode()).hexdigest()[:12]

a = [{"id": 1, "team": "billing"}, {"id": 2, "team": "returns"}]
b = list(reversed(a))
c = [{"id": 1, "team": "billing"}, {"id": 2, "team": "delivery"}]
print(fingerprint(a) == fingerprint(b), fingerprint(a) == fingerprint(c))
```

It prints:

```text
True False
```

Order does not change the fingerprint; one changed label does.

## Example 3. Choosing a drift threshold from normal weeks

```python
normal_oov = [0.000, 0.001, 0.000, 0.002]
normal_psi = [0.004, 0.011, 0.007, 0.009]
print("highest normal OOV:", max(normal_oov), " highest normal PSI:", max(normal_psi))
oov_alarm, psi_alarm = 0.02, 0.1
print("margin over normal: OOV x", round(oov_alarm / max(normal_oov)), " PSI x", round(psi_alarm / max(normal_psi)))
```

It prints:

```text
highest normal OOV: 0.002  highest normal PSI: 0.011
margin over normal: OOV x 10  PSI x 9
```

Both alarms sit well above anything seen in normal weeks, so they stay quiet until something real changes.

## Example 4. Reading a gate decision

| Candidate | Golden | Recent | Gate says |
|---|---|---|---|
| Current model (v1) | 0.78 | 0.64 | (baseline) |
| Last 3 weeks | 0.86 | 0.89 | promote |
| Last week only | 0.71 | 0.91 | refuse: forgot older cases |
| Noisy labels | 0.80 | 0.60 | refuse: worse on recent data |

**Scenario.** *"The last-week model is the best on new tickets, ship it."* It is 7 points worse on the golden set, which covers billing, delivery and returns as they still are. Customers with ordinary problems would pay for the gain on app tickets.

## Example 5. The server that scaled with the day's own numbers

A late-delivery model learned that an order far above the usual value is risky. On a big sales day, every order is large. The same model, the same data, scaled in two ways (exercise 6).

```python
import numpy as np

rng = np.random.default_rng(7)
train = rng.normal(20000, 6000, 1000)              # order values in training, in naira
mean, std = train.mean(), train.std()


def risky(z):
    """The model learned: an order more than 1.5 spreads above average is risky."""
    return z > 1.5


big_day = rng.normal(34000, 6000, 200)             # a sales day: every order is large
frozen = risky((big_day - mean) / std).mean()
daily = risky((big_day - big_day.mean()) / big_day.std()).mean()
print(f"training mean {mean:,.0f}, spread {std:,.0f}")
print(f"flagged with the training numbers: {frozen:.0%}")
print(f"flagged with the day's own numbers: {daily:.0%}")
```

It prints:

```text
training mean 19,566, spread 5,648
flagged with the training numbers: 84%
flagged with the day's own numbers: 8%
```

**Scenario.** *"The model never flags anything on sales days."* The server scaled each day with that day's own mean, so a day of large orders looked like an ordinary day after scaling. With the mean and spread saved from training, the model sees what really changed. This is training-serving skew, and it is fixed by saving the preprocessing numbers with the model version.

*What if* sales days really are fine and the model is simply wrong about them? Then the frozen numbers are still right, and the model needs retraining on data that includes sales days. Skew and drift are different problems with different fixes.

## Example 6. A shadow week in a few lines

The retrained router ran in shadow for a week (exercise 7). Agreement alone says little; the interesting part is where the two models differ, and who was right there.

```python
from collections import Counter

# one week of shadow traffic: (live team, shadow team, the right team or None)
week = ([("billing", "billing", "billing")] * 52 + [("delivery", "delivery", None)] * 30
        + [("delivery", "app", "app")] * 9 + [("delivery", "app", None)] * 5
        + [("returns", "billing", "returns")] * 4)

agree = sum(live == shadow for live, shadow, _ in week) / len(week)
print(f"{len(week)} tickets, the models agree on {agree:.0%}")
for (live, shadow), n in Counter((l, s) for l, s, _ in week if l != s).most_common():
    labelled = [t for l, s, t in week if (l, s) == (live, shadow) and t]
    right = Counter("live" if t == live else "shadow" for t in labelled)
    print(f"  {live:8} -> {shadow:8} {n:2} tickets, labelled {len(labelled)}: "
          f"live right {right['live']}, shadow right {right['shadow']}")
```

It prints:

```text
100 tickets, the models agree on 82%
  delivery -> app      14 tickets, labelled 9: live right 0, shadow right 9
  returns  -> billing   4 tickets, labelled 4: live right 4, shadow right 0
```

**Scenario.** *"82% agreement, that sounds bad."* It is neither bad nor good by itself. The new model sends app tickets to the app team, and it is right on all 9 labelled ones: that is the launch the retraining was for. But it now sends returns tickets to billing and is wrong on all 4. Fix that slice before the canary, or at least watch it in the canary's metrics.

*What if* no shadow ticket had been labelled yet? Then you would know where the models differ, but not who is right. Ask the support team to label a sample of the disagreements first: they are the cheapest labels with the most information.

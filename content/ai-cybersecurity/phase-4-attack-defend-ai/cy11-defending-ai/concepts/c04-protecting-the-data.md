---
id: c04
title: Protecting the data, and shrinking the gap
minutes: 55
---

## Concept

In cy10 you measured two data leaks: a model reproducing a memorised secret, and membership inference riding on the confidence gap between training members and outsiders. The defences are plain, and you measure each. **Keep secrets out of training data** so there is nothing to memorise, and **shrink the confidence gap** so a membership attacker cannot tell members from non-members. The deliverable is the attacker's accuracy before and after: a gap near zero means the attacker is reduced to guessing.

## Deep dive

**Keep secrets out.** The surest defence against a model reproducing a secret is that the secret was never in the training data. That means scrubbing training text for secret-shaped patterns (keys, card numbers, personal data) before training, and keeping a canary test (cy10) to confirm the model memorises nothing rare. For a model you cannot retrain, filter its outputs for secret-shaped text so a leak never leaves the building. This is a data-hygiene control, not a model trick, and it is the one that works.

**Shrink the gap.** Membership inference needs a difference between how the model behaves on members and non-members. Several controls reduce it:

- **Don't expose raw confidence.** Round or bucket the scores you return, so the fine differences the attacker reads are gone. This alone blunts the easiest attack.
- **Regularise / train less aggressively.** A model that does not overfit (cy08) is less certain on its training points, so the gap narrows.
- **Add noise during training (differential privacy).** The formal version: training with calibrated noise bounds how much any one record can change the model, which bounds what an attacker can learn about membership. You study the idea and measure the effect, you do not implement a DP trainer here.

You measure the gap and a threshold attacker's accuracy (cy10) before and after. A defence that moves the attacker from 1.0 to near 0.5 (guessing) is working; one that leaves the gap wide is not. Map each to the **OWASP ML** and **NIST** privacy mitigations. All of it on a model and synthetic data you own.

## Technical example

Measure the threshold attacker before, then apply the simplest effective defence, stop returning per-example confidence, and re-measure. With no confidence to read, the attacker has no signal. Deterministic, NumPy.

```python
import numpy as np

members = np.array([0.95, 0.90, 0.99, 0.88, 0.92])
non_members = np.array([0.80, 0.75, 0.85, 0.72, 0.78])
truth = np.array([1] * len(members) + [0] * len(non_members))

# before: the API returns confidence, so the attacker reads the gap
conf = np.concatenate([members, non_members])
thr = (members.mean() + non_members.mean()) / 2
before = float(np.mean((conf > thr).astype(int) == truth))

# defence: return only the label, not confidence -> every score is the same flat value
flat = np.full(len(truth), 0.5)
after = float(np.mean((flat > 0.5).astype(int) == truth))   # no score clears the bar; all guessed "non"
print(f"membership attacker accuracy: before {before:.2f}, after {after:.2f}")
```

It prints:

```text
membership attacker accuracy: before 1.00, after 0.50
```

With confidence exposed, the threshold attacker is perfect; remove it and the attacker is reduced to the base rate, 0.50 here, which is pure guessing. Not exposing raw confidence is the cheapest privacy control there is. Exercise E04 builds this, and a stronger defence (regularisation, noise) shrinks the gap even while some confidence is still returned.

## Real-life scenario

A model's API returns confidence to four decimals. A red team shows a membership attacker reads it almost perfectly. The team buckets the returned score to one decimal and regularises the next training run; re-measured, the attacker is near guessing, and the membership leak is closed without changing the product's answers.

*What if they had scrubbed secrets but left raw confidence exposed?* Memorisation would be handled and membership inference still open. The two leaks need two defences.

*What if they reported "we improved privacy" with no attacker-accuracy number?* No one could tell whether the gap actually shrank. The before-and-after is the proof.

## Common mistakes

- Trusting a model not to repeat a secret instead of keeping it out of training.
- Exposing raw, fine-grained confidence, the membership attacker's easiest signal.
- Fixing memorisation and ignoring the membership gap, or the reverse.
- Reporting a privacy fix with no change in attacker accuracy.
- Testing on real people's data instead of synthetic data you own.

## Check yourself

1. What are the two data leaks from cy10, and the plain defence for each?
2. Why is keeping a secret out of training better than hoping the model won't repeat it?
3. How does rounding returned confidence blunt membership inference?
4. What does differential privacy bound, and what does that mean for an attacker?
5. What number proves a privacy defence worked?

## Sources

Composed from the OWASP ML Security Top 10 (model inversion, membership inference), NIST AI 100-2 (privacy mitigations), and Module cy10's data-exposure measurements.

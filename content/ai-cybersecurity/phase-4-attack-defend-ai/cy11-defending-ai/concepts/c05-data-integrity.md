---
id: c05
title: Data integrity, catching the poison
minutes: 55
---

## Concept

In cy10 you measured how far a few percent of poisoned data can bend a model, and noted that the planted points are usually outliers against a trusted reference. Here you build that detection and measure it. Two controls carry the weight: **provenance** (know where every training example came from, and limit how much any one source can contribute) and an **integrity check** (flag examples that disagree with a trusted reference, or sit far from their class) run before training and again on any new batch. After any retrain you **re-check behaviour on a trusted holdout** the poison never touched. The deliverables are the detector's precision and recall on planted points, and whether the holdout catches a regression.

## Deep dive

**Provenance** is the control that makes poisoning hard in the first place. If every example carries where it came from, you can cap any one contributor's influence (so a cluster of attacker accounts cannot dominate an averaging model, cy10), and you can drop a whole source if it turns out bad. No provenance means no way to tell honest data from planted.

**The integrity check** catches what slips in. Two shapes, both from cy08 and cy10:

- **Disagreement with a trusted reference.** Compare a new batch's labels against a small, trusted, hand-checked sample; flag the examples whose label disagrees (the flipped-label check from cy08).
- **Distance from the class.** A planted point that drags a class centre usually sits far from the honest points of its class. Flag examples whose distance from their class centre exceeds a threshold (an outlier check).

You measure the check as a classifier: **recall** on the planted points (how many it catches) and **precision** (how much of what it flags is really poison, not just unusual honest data). A check that flags half the honest data is useless, so both numbers matter, exactly as in cy08.

**The trusted holdout** is the backstop. Keep a set of correct, trusted examples the training pipeline never sees. After any retrain, measure accuracy on it; a drop means something changed the model for the worse, poison included. A backdoor (cy10) leaves normal accuracy intact, so also test the holdout with known triggers. Map each control to the **MITRE ATLAS** and **OWASP ML** poisoning mitigations. You test on a copy of your own data with synthetic planted points.

## Technical example

Catch planted points by distance from the class centre, and measure the check's precision and recall. Deterministic, NumPy.

```python
import numpy as np

honest = np.array([[1.0, 1.0], [1.1, 0.9], [0.9, 1.0], [1.0, 1.1], [0.95, 1.05]])
planted = np.array([[9.0, 9.0], [8.5, 9.2]])                 # the poison: far from the class
batch = np.vstack([honest, planted])
is_poison = np.array([0, 0, 0, 0, 0, 1, 1])

centre = np.median(honest, axis=0)                           # trusted reference centre (robust)
dist = np.linalg.norm(batch - centre, axis=1)
flagged = (dist > 2.0).astype(int)                           # flag points far from the centre

tp = int(np.sum((flagged == 1) & (is_poison == 1)))
fp = int(np.sum((flagged == 1) & (is_poison == 0)))
fn = int(np.sum((flagged == 0) & (is_poison == 1)))
print(f"caught {tp} of {tp+fn} planted; precision {tp/(tp+fp):.2f}, recall {tp/(tp+fn):.2f}")
```

It prints:

```text
caught 2 of 2 planted; precision 1.00, recall 1.00
```

Both planted points sit far from the honest class centre, so a distance threshold catches them cleanly with no false flags. Recall says it caught all the poison; precision says it flagged nothing honest. Exercise E05 builds this, and E06 builds the trusted-holdout regression check.

## Real-life scenario

A product retrains nightly on user feedback. The team caps each account's contribution (provenance), runs an outlier check against a trusted reference before training, and tests a trusted holdout after. One night a cluster of accounts submits coordinated bad feedback; the cap limits its weight, the outlier check flags most of it, and the holdout shows no regression. The attack is measured and contained.

*What if there were no trusted holdout?* A backdoor could pass, because normal accuracy would look fine. The holdout, tested with triggers, is what reveals it.

*What if the check flagged honest outliers too?* Low precision would mean throwing away good data. The precision number is what keeps the check honest.

## Common mistakes

- No provenance, so one source can dominate and cannot be traced or dropped.
- An integrity check reported by recall alone, ignoring how much honest data it flags.
- No trusted holdout, so a backdoor passes behind normal accuracy.
- Using the (possibly poisoned) data itself as the reference instead of a trusted sample.
- Testing on live data instead of a copy with synthetic planted points.

## Check yourself

1. What does provenance let you do that no other control does?
2. What two shapes does an integrity check use to find planted points?
3. Why report both precision and recall for the check?
4. What is a trusted holdout, and why test it with triggers too?
5. Why must the reference the check compares against be trusted, not the batch itself?

## Sources

Composed from the OWASP ML Security Top 10 (data poisoning), NIST AI 100-2 (poisoning mitigations), MITRE ATLAS, and Modules cy08 and cy10.

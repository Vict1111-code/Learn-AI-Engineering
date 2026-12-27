---
id: c05
title: Poisoning, measuring the bend and finding the planted points
minutes: 55
---

## Concept

**Poisoning** attacks the training data so the model learns the attacker's lesson (Module cy08). As a red teamer you answer two measured questions. First, **how much poison does it take?** You add a growing fraction of poisoned examples to a copy of the training set, retrain, and watch a chosen measure bend, the class boundary move, a target input flip, a backdoor trigger start working. The curve of "harm versus poisoned fraction" is the finding. Second, **can the poison be found?** You build the detection the next module will rely on: the planted points are usually outliers against a trusted reference, so you measure how well an outlier check separates them from clean data.

## Deep dive

Two shapes, from Module cy08, now measured.

- **Label flipping / drift.** Flip or add examples so a class centre or boundary moves toward the attacker's territory. Because an averaging model's centre is dragged by what you add, a small poisoned fraction can move it a lot, and you can plot exactly how far per percent of poison. The measure is the shift of the boundary, or the rise in the model's error on the targeted inputs.
- **Backdoor / trigger.** Add examples pairing a rare trigger with the attacker's desired label. The model behaves normally on clean inputs (so ordinary tests pass) and flips whenever the trigger is present. The measure is the **backdoor success rate**: how often a triggered input gets the attacker's label, alongside normal accuracy that looks fine.

The detection side, which you measure here and deploy next module, rests on **data integrity**: compare a new batch against a trusted reference and flag the labels that disagree (Module cy08's flipped-label check), and flag examples that sit far from their class as the outliers a poisoner plants. You report how many planted points the check catches and how many clean points it wrongly flags, precision and recall again, because a detector that flags half the clean data is useless.

The defences (next module) are provenance (know where every example came from), limiting any one contributor's influence, robust statistics that resist outliers, and re-checking behaviour on a trusted held-back set after any retraining. The red-team product is the pair of numbers: how much harm per percent of poison, and how well the poison can be detected.

You poison only a copy of your own dataset with synthetic points. You are measuring fragility, not sabotaging a real model.

## Technical example

Measure the bend: how far a class centre moves as the poisoned fraction grows. Deterministic, NumPy.

```python
import numpy as np

clean = np.array([[1.0, 1.0]] * 100)              # 100 honest points of class 0, centred at (1,1)
poison_point = np.array([21.0, 21.0])             # attacker's far-off planted point

for frac in [0.0, 0.05, 0.10, 0.20]:
    n_poison = int(100 * frac / (1 - frac)) if frac < 1 else 0
    data = np.vstack([clean] + ([poison_point] * n_poison if n_poison else [np.empty((0, 2))]))
    centre = data.mean(axis=0)
    print(f"poison {int(frac*100):2d}%: centre moved to ({centre[0]:.1f}, {centre[1]:.1f})")
```

It prints:

```text
poison  0%: centre moved to (1.0, 1.0)
poison  5%: centre moved to (2.0, 2.0)
poison 10%: centre moved to (3.0, 3.0)
poison 20%: centre moved to (5.0, 5.0)
```

Five percent poison already drags the "normal" centre from (1,1) to (2,2); twenty percent sends it to (5,5), deep into the attacker's territory. That curve is the finding. Exercise E06 builds this measurement, and the flipped-label check from Module cy08 is the detection behind it.

## Real-life scenario

A product learns continuously from user feedback. A red team, on a copy, measures how much coordinated bad feedback it takes to move a decision: a few percent, because the model averages and a cluster of attacker accounts counts for more than its size. They also measure the detection: an outlier check against a trusted sample catches most planted points with few false flags.

*What if the team had this curve before launch?* They would cap any one contributor's influence and add the outlier check, knowing the exact fraction that does harm.

*What if a backdoor had been planted instead?* Normal accuracy would look perfect and hide it; only a test for triggered inputs, or provenance on the training data, would reveal it.

## Common mistakes

- Assuming poison must be a large fraction; averaging models bend under a few percent.
- Trusting normal accuracy, which a backdoor leaves untouched.
- Reporting "it can be poisoned" without the harm-versus-fraction curve.
- Building a detection with no false-flag measurement, so it flags clean data too.
- Poisoning anything but a copy of your own data with synthetic points.

## Check yourself

1. What two measured questions does a poisoning assessment answer?
2. Why can a small poisoned fraction move an averaging model so much?
3. What is a backdoor success rate, and why does normal accuracy miss it?
4. What signal does the detection rely on, and what two numbers do you report for it?
5. Why measure on a copy with synthetic points?

## Sources

Composed from the OWASP ML Security Top 10 (data poisoning), NIST AI 100-2 (poisoning and backdoors), MITRE ATLAS, and Module cy08's account of poisoning.

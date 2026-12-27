---
id: c02
title: Hardening against evasion, and catching the nudge
minutes: 55
---

## Concept

In cy10 you measured evasion: the fraction of correct inputs an attacker could flip with a small, bounded change. The defence has two halves, and you measure both. **Harden** the model so the nudge has to be bigger to work (a bigger budget for the same success), and **detect** the inputs that sit suspiciously close to the boundary or far outside the normal range, so an attempt raises a hand. Neither is a wall: a determined attacker with a big enough budget still flips some inputs. The deliverable is the new, lower attack success rate at a fixed budget, and the detector's recall on attempted evasions.

## Deep dive

**Hardening** raises the cost of a flip. The ideas, from the model-security literature:

- **Bound and sanitise inputs.** Reject or clip values outside the range real data occupies. An attacker's nudge often pushes a feature past anything natural; clipping removes that lever.
- **Reduce sensitivity.** A model with smaller weights (regularisation) moves its output less for the same input change, so the flip distance grows. This is the same `score / strongest_weight` from cy08, now with a smaller strongest weight.
- **Adversarial training.** Train on nudged examples labelled correctly, so the model learns to hold its answer under small changes. (You study the idea; you do not retrain a large model here.)

**Detection** catches the attempt. An evasion input is often **out of distribution**: a feature value far from what training data showed, or a point suspiciously close to the decision boundary. An out-of-distribution (OOD) detector flags inputs whose distance from the normal range exceeds a threshold, and the app routes a flagged input to a human or refuses it. You measure the detector as a classifier (cy08): recall on real evasion attempts, precision over a normal mix.

The honest report pairs the two numbers from cy10 with their new values: attack success rate at budget B fell from X to Y after hardening, and the OOD detector catches R of attempted evasions. Both map to **MITRE ATLAS** mitigations (input restoration, adversarial-example detection). As always, you harden and test on a model and data you own.

## Technical example

Harden by regularising the model so it is less sensitive, then re-measure evasion success. A flip distance is `margin / strongest_weight` (cy08); shrinking the strongest weight raises every flip distance, so fewer inputs fall within the attacker's budget. Deterministic, NumPy.

```python
import numpy as np

margins = np.array([0.3, 0.6, 1.5, 3.0])   # four correct (class-1) inputs, by score margin
budget = 0.5

before = margins / 1.5    # strongest weight 1.5 before regularisation
after = margins / 1.0      # regularisation shrank the strongest weight to 1.0: a flip costs more
asr_before = float(np.mean(before <= budget))
asr_after = float(np.mean(after <= budget))
print(f"evasion success at budget {budget}: before {asr_before:.2f}, after {asr_after:.2f}")
```

It prints:

```text
evasion success at budget 0.5: before 0.50, after 0.25
```

Before regularisation two of the four inputs flip within the budget; after, only one does, because every flip distance grew. The number, before and after, is the finding. Exercise E02 builds the out-of-distribution detector that catches the attempts hardening alone misses.

## Real-life scenario

A fraud model is evaded by transactions with one field pushed to an absurd value. The team clips every field to the range real transactions occupy and adds an OOD flag on anything still extreme. Re-measured, the attack success rate at the old budget drops sharply, and the attempts that remain get flagged for a human.

*What if they had only clipped and not detected?* A cleverer attacker nudges within the bounds; with no detector, nothing raises a hand. Hardening and detection cover each other's misses.

*What if they reported "we hardened the model" with no number?* No one could tell whether the fix helped. The before-and-after rate is the proof.

## Common mistakes

- Claiming a model is "robust" with no attack-success-rate before and after.
- Hardening without detection, so in-bounds attacks pass silently.
- Detection without hardening, so every near-boundary input becomes an alert.
- Clipping to a guessed range instead of the range real data occupies.
- Forgetting that a big-enough budget still wins; the report states residual risk.

## Check yourself

1. What are the two halves of defending against evasion, and what does each measure?
2. How does clipping inputs to the normal range raise the cost of a flip?
3. Why does a smaller strongest weight increase the flip distance?
4. What makes an evasion input "out of distribution", and how does a detector use that?
5. Why must the report state a residual risk even after hardening?

## Sources

Composed from the OWASP ML Security Top 10 (evasion), NIST AI 100-2 (evasion mitigations), MITRE ATLAS, and Module cy10's evasion measurement.

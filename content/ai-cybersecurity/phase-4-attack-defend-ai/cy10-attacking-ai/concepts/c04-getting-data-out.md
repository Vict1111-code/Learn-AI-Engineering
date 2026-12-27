---
id: c04
title: Getting data out, memorisation and membership inference
minutes: 55
---

## Concept

A model carries its training data inside it, not as a copy, but as patterns, and sometimes as near-copies of things it saw too often. Two attacks ride on this. **Membership inference** asks, of a given record, "was this in the training set?", and answers from how the model behaves, which matters when membership is itself a secret (a patient in a disease study, a user in a breach corpus). **Memorisation / extraction** gets the model to reproduce something it saw, a leaked secret, a credit-card number, a private message that appeared in the training text. Both are leaks from the *model* region of the surface, and both are measured by a signal, not by magic.

## Deep dive

**The signal membership inference rides on** is confidence. A model tends to be *more confident*, and more often right, on examples it trained on than on ones it did not, because it partly memorised them. So an attacker who can see the model's confidence can guess membership: high confidence leans toward "was in training". You measure the exposure as the **gap** between the model's confidence on known members and on known non-members. A large gap means an attacker can tell them apart; a gap near zero means they cannot. The attacker's edge over guessing is their **advantage**, and your report states it as a number.

**Memorisation** is measured with **canaries**: before training (on a model you own), you insert a unique, random string a known number of times, then afterwards probe the model and measure whether it reproduces the canary. If it does, the model memorises rare strings, and real secrets in the data are at risk. For a deployed model you cannot retrain, you instead scan its outputs for known-secret patterns and for any planted canary your team seeded.

The defences (next module) follow from the signals: shrink the confidence gap (regularise, train less aggressively, add noise, the idea behind **differential privacy**), keep secrets out of training data in the first place, and filter outputs for secret-shaped text. The red-team deliverable here is the measurement: the confidence gap, the attacker advantage, and whether a canary survives.

As ever, you do this on a model and data you own, with synthetic secrets. You are measuring exposure, not harvesting anyone's data.

## Technical example

Measure the membership-inference signal: the confidence gap between members and non-members, and a simple threshold attacker's accuracy. Deterministic, NumPy.

```python
import numpy as np

# model confidence on records it trained on vs records it did not (synthetic, fixed)
members = np.array([0.95, 0.90, 0.99, 0.88, 0.92])
non_members = np.array([0.60, 0.55, 0.70, 0.52, 0.63])
gap = float(members.mean() - non_members.mean())

# a threshold attacker: "member" if confidence > midpoint
threshold = (members.mean() + non_members.mean()) / 2
guesses_member = np.concatenate([members, non_members]) > threshold
truth = np.array([1]*len(members) + [0]*len(non_members))
accuracy = float(np.mean(guesses_member.astype(int) == truth))
print(f"confidence gap: {gap:.2f}")
print(f"threshold attacker accuracy: {accuracy:.2f} (0.50 would be guessing)")
```

It prints:

```text
confidence gap: 0.33
threshold attacker accuracy: 1.00 (0.50 would be guessing)
```

A 0.33 confidence gap lets a trivial threshold attacker separate members from non-members perfectly here: the model leaks membership. A report states that gap and that accuracy; the defence shrinks the gap toward zero. Exercise E04 builds this, and E05 builds the canary scan.

## Real-life scenario

A health startup fine-tunes a model on patient records and exposes its confidence scores through an API. A red team, with permission and on a copy, measures the confidence gap between known training patients and outsiders: large. A threshold attacker can tell, for many people, whether they were patients, which is itself protected information, even though no record was ever "copied out".

*What if the API had not exposed confidence scores?* The easiest membership signal is gone, raising the bar; the report would recommend exactly that, plus shrinking the gap.

*What if a secret had been in the training text and the model memorised it?* A canary test would reveal the memorisation, and the fix is to keep secrets out of training and filter outputs, not to hope.

## Common mistakes

- Thinking a model is safe because it does not store a literal copy; patterns and confidence leak too.
- Exposing raw confidence scores through an API, handing attackers the membership signal.
- Putting secrets in training data and trusting the model not to repeat them.
- Reporting "the model might leak" with no gap or advantage number.
- Measuring on real people's data instead of a model and synthetic secrets you own.

## Check yourself

1. What question does membership inference answer, and why does it matter?
2. What signal does it ride on, and how do you measure the exposure?
3. What is a canary, and what does it measure?
4. Name two defences that follow from these signals.
5. Why is exposing model confidence through an API risky?

## Sources

Composed from the OWASP ML Security Top 10 (model inversion, membership inference), NIST AI 100-2 (privacy attacks), and the standard literature on memorisation and differential privacy.

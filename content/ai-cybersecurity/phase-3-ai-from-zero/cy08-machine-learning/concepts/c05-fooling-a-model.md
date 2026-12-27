---
id: c05
title: Fooling a model, the smallest nudge that flips a prediction
minutes: 55
---

## Concept

A model does not understand; it computes. That gap is a door. An **adversarial example** is an input changed by a tiny, deliberate amount, often too small for a person to notice, that flips the model's answer. A stop sign with a few stickers still reads as a stop sign to you and as "speed limit" to a car's model. An email reworded by a hair still reads as phishing to you and as "safe" to the filter. This is the attacker's first move against a deployed model, and it works because the model drew a sharp boundary through a space it only ever saw a few points of.

The defender's reason to learn this is not to build the attack. It is to know that a model's answer can be *pushed*, to measure how easily, and to design so that one model's answer is never the only thing standing between an attacker and what they want.

## Deep dive

Picture the simplest classifier: it scores an input and says "attack" if the score crosses a threshold. The score is built from the features with weights, so each feature has a direction and a strength of influence. To flip the answer with the least change, an attacker moves the features that have the most influence, in the direction that lowers the score, just past the line. The more influence a feature has (the larger its weight), the less you need to move it to change the outcome. That is why the needed nudge can be so small: the attacker spends their budget on exactly the features the model leans on hardest.

Three things make models easy to fool, and name the defences:

- **A boundary learned from few examples** generalises thinly near the edge, where the attacker operates. More and more varied training data helps.
- **Features the attacker controls.** If the model leans on something the attacker can freely change (a word in an email, a byte in a file), that is the lever. Lean on features that are costly for an attacker to change.
- **One model, final say.** If a single model's output triggers an irreversible action, one flip wins. Keep a human, a second signal, or a cost on the action, so a single fooled model is not catastrophic. This is lesson 6's point and the whole course's: the model is a layer, not the wall.

You can *measure* a model's fragility without ever attacking anything real: take correctly-classified inputs, find how small a change flips them, and report the distribution. A model flipped by tiny changes is brittle; one that needs large, visible changes is more robust. This measurement is a defensive tool, and it is what exercise E07 builds.

## Technical example

A linear score with a threshold, and the smallest nudge to one feature that flips it. No attack target, just arithmetic on a made-up model.

```python
import numpy as np

weights = np.array([2.0, -1.0, 0.5])      # the model's learned influence per feature
threshold = 0.0                           # predict "attack" (1) if score > threshold

def score(x):
    return float(weights @ x)

def label(x):
    return int(score(x) > threshold)

x = np.array([1.0, 0.0, 0.0])             # scores 2.0 -> predicted attack
print("start score:", score(x), "label:", label(x))

# flip by moving only feature 0 (the one with the most influence).
# score must drop from 2.0 to just below 0, so feature 0 moves by just over 2.0/2.0 = 1.0
nudge = (score(x) - threshold) / weights[0] + 1e-9
x2 = x.copy(); x2[0] -= nudge
print("nudge on feature 0:", round(nudge, 4))
print("new score:", round(score(x2), 4), "label:", label(x2))
```

It prints:

```text
start score: 2.0 label: 1
nudge on feature 0: 1.0
new score: -0.0 label: 0
```

A change of just over 1.0 to the most influential feature flipped "attack" to "normal". Had the attacker pushed feature 2 (weight 0.5) instead, they would have needed four times the change. They attack where the model is most sensitive. E07 measures this nudge across many inputs, so you can say how brittle a model is.

## Real-life scenario

A company relies on a single model to auto-approve refunds under a threshold of "fraud risk". An attacker, probing with harmless test requests, notices which fields move the score most, then shapes requests that sit just under the line. The model was never breached; it was *steered*. Refunds flow.

*What if a refund above a small amount had always required a human glance?* The fooled model would approve small refunds at worst, and the costly ones would still meet a person. The model stays a useful filter without being a single point of failure.

*What if the model leaned on a feature the attacker could not easily control, like account age, instead of ones they type freely?* The nudge would cost the attacker something real, and the easy steering would be gone.

## Common mistakes

- Believing a model "understands", so its answer cannot be gamed.
- Letting a model lean hardest on features the attacker controls for free.
- Wiring a single model's output straight to an irreversible, valuable action.
- Never measuring robustness, so you cannot tell a brittle model from a sturdy one.
- Training on few, similar examples, leaving the boundary thin where attackers work.

## Check yourself

1. What is an adversarial example, in one sentence?
2. Why can the flipping nudge be so small? Which features does an attacker move, and why those?
3. Name two properties of a model that make it easy to fool, and the defence for each.
4. How can you measure a model's fragility without attacking anything real?
5. Why is "keep a human or a second signal on the valuable action" the strongest defence here?

## Sources

Composed from the OWASP Machine Learning Security Top 10 (evasion), NIST AI 100-2 on adversarial machine learning, and the standard account of adversarial examples against linear and neural classifiers.

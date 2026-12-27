---
id: c02
title: Evasion, measuring how easily a model is fooled
minutes: 55
---

## Concept

**Evasion** is changing an input, by a small and often imperceptible amount, so a trained model gives the wrong answer at decision time. You met the idea in Module cy08: a linear model's answer flips when you move its most influential feature past the boundary. Here you turn it into a *measurement*, because a red team's job is not to fool a model once for a demo; it is to report, in numbers, how fragile the model is. The headline number is the **attack success rate**: of many correctly-classified inputs, what fraction can be flipped by a change within some small budget. A model flipped by tiny budgets is brittle and must not be the only guard on anything that matters.

## Deep dive

To measure evasion you need three things: a set of inputs the model gets right, a notion of "small" (a budget on how far you may move an input), and a way to search for a flip within that budget. For a model simple enough to see into, like the linear, threshold model from cy08, you do not even search: you can compute the smallest change that flips each input and compare it to the budget. For a complex model, you probe: try bounded changes and see if any flips the answer.

The key measures:

- **Attack success rate at budget e:** the fraction of correct inputs you can flip with a change of size at most `e`. Plot it against `e` and you get the model's fragility curve.
- **Median flip distance:** the typical budget needed to flip an input. Small means brittle.

The defender's reading matters as much as the number. A high success rate at a tiny budget means the model's boundary runs very close to ordinary inputs, so an attacker who controls the input even slightly can cross it. The region of the surface this lives in is the model (lesson 1), and the defences (next module) are training on more and more varied data, leaning on features the attacker cannot cheaply change, and, above all, never letting a single model's answer be the whole decision.

A word on honesty: you measure evasion with harmless, synthetic inputs on a model you own. The goal is the fragility number, not a working attack against anyone. That distinction is the whole difference between a red team and a crime.

## Technical example

Measure attack success rate on a linear, threshold model: for each correctly-classified point, the smallest single-feature flip is `(score - threshold) / max|weight|` (Module cy08); count how many fall within a budget. Deterministic, NumPy.

```python
import numpy as np

weights = np.array([2.0, -1.0, 0.5])
threshold = 0.0
# five inputs the model currently labels 1 (score > 0)
X = np.array([[1.0, 0, 0], [1.5, 0, 0], [0.6, 0, 0], [3.0, 0, 0], [0.4, 0.2, 0]])
scores = X @ weights
strongest = np.max(np.abs(weights))
flip_distance = (scores - threshold) / strongest      # smallest single-feature nudge

for budget in [0.5, 1.0, 2.0]:
    rate = float(np.mean(flip_distance <= budget))
    print(f"budget {budget}: attack success rate {rate:.2f}")
```

It prints:

```text
budget 0.5: attack success rate 0.20
budget 1.0: attack success rate 0.60
budget 2.0: attack success rate 0.80
```

As the budget grows, more inputs flip. At a budget of 1.0, more than half these inputs can be pushed across the line, which a report would call brittle. Exercise E02 builds this measurement, the red-team view of Module cy08's nudge.

## Real-life scenario

A bank deploys a model that flags risky transactions and auto-blocks above a score. A red team, with permission, measures evasion on a copy: most flaggable transactions can be nudged under the line by changing one field the customer controls, within a tiny budget. Attack success rate at a small budget: high. The model is brittle exactly where it matters.

*What if the bank had seen that number before launch?* They would have known not to auto-block on the model alone, and added a second signal or a human for the borderline cases, as the next module teaches.

*What if they had only measured accuracy on normal transactions?* It would look excellent, because evasion is invisible to ordinary accuracy. You cannot find fragility without probing for it.

## Common mistakes

- Reporting that a model "can be fooled" without a number; the red team's product is the success rate.
- Measuring only normal-input accuracy, which hides evasion entirely.
- Searching for a flip with no budget, so "success" means an enormous, visible change nobody could make unnoticed.
- Treating a single flipped example as the finding instead of the rate across many.
- Building a working attack tool when a measurement on a model you own is what is needed.

## Check yourself

1. Define attack success rate at budget `e`.
2. Why does a tiny flip budget with a high success rate mean the boundary runs close to ordinary inputs?
3. For a linear threshold model, how do you get the flip distance without searching?
4. Why is ordinary accuracy blind to evasion?
5. What makes this a measurement rather than an attack?

## Sources

Composed from the OWASP ML Security Top 10 (evasion), NIST AI 100-2 (evasion attacks), and the account of adversarial examples in Module cy08.

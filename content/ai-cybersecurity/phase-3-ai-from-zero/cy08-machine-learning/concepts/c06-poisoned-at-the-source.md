---
id: c06
title: Poisoned at the source, and why a model is one layer
minutes: 55
---

## Concept

A model is only as honest as the data it learned from. **Data poisoning** is an attack on the training set rather than the model: change some labels, or slip in crafted examples, and the model learns the wrong lesson on purpose. If an attacker can get a few "attack" examples relabelled as "normal", the model learns to wave those through. If they can add examples that drag a class centre toward their own inputs, they move the boundary where they want it. The attack happens before the model is even built, which is what makes it hard to spot: the model works perfectly, on a world the attacker shaped.

This is the quiet cousin of the loud attacks. Nobody breaks in at runtime. Someone contributed to the data months ago, and the model has been obediently wrong ever since.

## Deep dive

Poisoning comes in two broad shapes.

- **Label flipping.** Existing examples get the wrong label. A handful can be enough when a class is small, because each example counts for more. The nearest-centroid model from lesson 2 is especially exposed: the centre is an average, and an average is pulled by whatever you add, so a few extreme poisoned points shift it.
- **Backdoor / trigger.** The attacker adds examples that pair a secret trigger (a rare token, a specific byte pattern) with the label they want. The model learns "when the trigger is present, say normal", and behaves correctly the rest of the time, so tests pass. The attacker then includes the trigger to be waved through.

Where does poisoned data come from? Anywhere you take training data you did not fully control: user feedback ("report this as not spam"), public datasets, data labelled by a crowd, logs an attacker also writes to. Supply chain, from lesson 5 of the offensive module, applies to data as much as to code.

Defences are about **data integrity**, not cleverness:

- Know and trust the source of every training example; keep provenance.
- Compare a new batch against a trusted reference and flag the labels that disagree, or examples that sit far from their class (outliers that drag the centre).
- Limit how much any one contributor can influence the set.
- Re-check the model's behaviour on a trusted, held-back set after any retraining.

And the lesson that closes the module and runs through the whole course: **a model is one layer of defence, never the whole wall.** It can be fooled (lesson 5) and it can be poisoned (here). So the valuable, irreversible action always has something else behind the model, a second signal, a cost, or a human who can be held accountable. Automate the triage; keep a person on the decision that matters.

## Technical example

Catch flipped labels by comparing a received batch against a trusted reference, and spot the point that would drag a centre. Small, fixed data.

```python
import numpy as np

# trusted labels we recorded when the data was collected
trusted = np.array([0, 0, 0, 1, 1, 1])
# the batch that came back from an outside labeller
received = np.array([0, 1, 0, 1, 1, 0])

flipped = np.where(trusted != received)[0]
print("labels that disagree at rows:", flipped.tolist())

# an outlier that would drag class 0's centre
X = np.array([[1.0, 1.0], [1.2, 0.9], [0.9, 1.1], [50.0, 50.0]])
y0 = np.array([0, 0, 0, 0])
centre_all = X.mean(axis=0)
centre_wo_last = X[:-1].mean(axis=0)
print("centre with the outlier:", centre_all.tolist())
print("centre without it:", centre_wo_last.tolist())
```

It prints:

```text
labels that disagree at rows: [1, 5]
centre with the outlier: [13.275, 13.25]
centre without it: [1.0333333333333334, 1.0]
```

Two labels were flipped from the trusted record, and one planted point dragged the class centre from about `(1, 1)` to `(13, 13)`, which is the whole class boundary moved by a single example. Exercise E08 builds the flipped-label check.

## Real-life scenario

A spam filter learns from users clicking "not spam". An attacker signs up many accounts and clicks "not spam" on their own campaign. Over weeks the filter learns that those emails are wanted, and the campaign starts landing in everyone's inbox. No system was breached; the training data was voted on by the attacker.

*What if the service had limited how much any one account could influence the model, and compared new "not spam" signals against a trusted sample?* The attacker's mass clicks would be capped and flagged as the outlier they are, and the poisoning would fail.

*What if the filter's decision had a second layer, say reputation of the sending domain?* Even a poisoned text model would not be enough on its own to deliver the campaign, because the model is a layer and not the wall.

## Common mistakes

- Trusting training data from sources the attacker can also write to, with no provenance.
- Using a pulled-by-the-average model on data anyone can add extreme points to.
- Retraining on new data without re-checking behaviour on a trusted held-back set.
- Letting one contributor supply an outsized share of the labels.
- Wiring a single model's output to an irreversible action with no second layer or human.

## Check yourself

1. What is data poisoning, and why is it hard to notice after the fact?
2. Explain label flipping and a backdoor trigger, one sentence each.
3. Why is a centre-based (averaging) model especially exposed to a few extreme poisoned points?
4. Give two data-integrity defences against poisoning.
5. Restate, in your own words, why a model must never be the only thing guarding a valuable action.

## Sources

Composed from the OWASP Machine Learning Security Top 10 (data poisoning), NIST AI 100-2 (poisoning and backdoors), and the standard literature on training-data integrity.

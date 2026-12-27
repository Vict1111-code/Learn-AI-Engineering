---
id: c04
title: Learning versus memorising, and how to catch overfitting
minutes: 55
---

## Concept

There are two ways a model can get a high score on its training data. It can **learn** the real pattern, which also works on new data, or it can **memorise** the training examples, which does not. The second is called **overfitting**, and it is the quiet failure behind most models that look great in development and disappoint in the world. A model that has memorised is like a student who learned the answers to last year's exam: perfect on that paper, lost on this year's.

The test for it is simple and you already have the tool from lesson 1. Measure the model on the training data *and* on a held-out set it never saw. If it scores high on training and much lower on held-out, it memorised. If it scores similarly on both, it learned something that generalises, even if that something is modest.

## Deep dive

Overfitting grows with the model's freedom. A model with many knobs can bend itself around every training point, including the noise, the one-off accidents that will not repeat. A model with few knobs is forced to find a simpler story, which is more likely to be the real one. This is the **bias-variance trade-off**: too simple and it misses the pattern (underfitting, high bias); too flexible and it chases the noise (overfitting, high variance). The sweet spot is in between, and you find it by watching the held-out score, not the training score.

Three defences, all cheap:

- **A held-out (validation) set.** Keep a slice of training data aside to tune choices on, so the real test set stays untouched until the end. Lesson 1's wall, applied again, one level in.
- **Cross-validation.** Split the training data into k folds, train on k−1 and check on the one left out, k times, and average. It uses the data better and gives a steadier estimate of how the model will generalise.
- **Simplicity.** Prefer fewer features and a less flexible model until the data earns more. A model you can explain is usually a model that generalises.

For security this matters twice over. A detector that overfits to last month's attacks will miss next month's, because attackers change, and the "noise" the model memorised was really just the particular attacks it happened to see. Generalisation is not a nicety here; it is whether the detector survives contact with a new adversary.

## Technical example

Watch memorising happen. We fit a one-nearest-neighbour rule, which simply remembers every training point, and score it on training (perfect, because each point is its own neighbour) and on held-out data (much worse). Small, fixed data.

```python
import numpy as np

rng = np.random.default_rng(1)
# two overlapping classes: no clean rule exists, so memorising is tempting
X = rng.normal(0, 1, size=(40, 2))
y = (X[:, 0] + rng.normal(0, 1, size=40) > 0).astype(int)
Xtr, ytr, Xte, yte = X[:30], y[:30], X[30:], y[30:]

def one_nn(Xq):
    preds = []
    for q in Xq:
        d = np.linalg.norm(Xtr - q, axis=1)
        preds.append(ytr[d.argmin()])
    return np.array(preds)

train_acc = float(np.mean(one_nn(Xtr) == ytr))
test_acc = float(np.mean(one_nn(Xte) == yte))
print("accuracy on training:", round(train_acc, 2))
print("accuracy on held-out:", round(test_acc, 2))
```

It prints:

```text
accuracy on training: 1.0
accuracy on held-out: 0.8
```

Perfect on the data it memorised, clearly lower on data it had not seen. That gap *is* the overfitting. A simpler rule would score lower on training and about the same, or better, on held-out, which is the trade you want. Exercises build the honest-measurement habit this rests on.

## Real-life scenario

A team trains a phishing-email classifier and it scores 100% on their test. They ship it. It misses a wave of new phishing within a week. Looking back, their test set was built from the *same batch* as their training set, same campaign, same templates, so "test" was really more training. The model had memorised that campaign's wording, not what phishing is.

*What if they had held out emails from a later week as the test?* The score would have been lower and honest, and would have warned them the model did not generalise across campaigns, which is exactly the thing a phishing detector must do.

*What if they had preferred a simpler model with a handful of robust features?* It might have scored a little lower on any single batch and held up far better across new ones, because it learned a pattern rather than a campaign.

## Common mistakes

- Trusting a high training score as proof the model is good.
- A test set drawn from the same batch or moment as training, so it is not really unseen.
- Adding features and flexibility until training accuracy is perfect.
- Tuning choices on the final test set, turning it into a validation set and losing the honest final number.
- Assuming a detector that fits today's attacks will catch tomorrow's.

## Check yourself

1. What is the one comparison that reveals overfitting?
2. State the bias-variance trade-off in your own words.
3. What is a validation set, and why keep it separate from the test set?
4. Why does overfitting matter especially for a security detector facing new attackers?
5. Why can a simpler model generalise better than a more flexible one?

## Sources

Composed from StatQuest's "Bias and Variance", the MLU-Explain bias-variance explainer, and the scikit-learn documentation on cross-validation.

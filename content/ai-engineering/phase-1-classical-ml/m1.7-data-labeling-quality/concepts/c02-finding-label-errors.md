---
id: c02
title: Finding the wrong labels you already have
minutes: 55
---

## In plain words

A teacher who marks 500 scripts will make a few mistakes. Nobody can mark them all again, but a second reader who never saw the marks can point to the scripts where the grade looks most wrong, and those are checked first. The second reader is sometimes wrong too, so a person makes the final decision, and the strange but correct script stays. Remember: let a model that did not train on a row point at suspicious labels, and let a person decide.

## Concept

Every real dataset contains wrong labels, including famous ones. A study of ten widely used test sets estimated that at least 3.3% of their labels were wrong on average ([Northcutt, Athalye and Mueller, 2021](https://arxiv.org/abs/2103.14749)). You cannot re-check 50,000 rows by hand, but you do not have to. A model trained on the other rows can point to the ones where it confidently disagrees with the label, and a person checks those first. This lesson explains that method, shows what it is worth, and warns where it goes wrong.

## Deep dive

**Two kinds of noise.** *Random* noise (a slip of the finger) hurts, but models partly average it out. *Systematic* noise (everyone labels sarcastic praise as positive) is worse, because the model learns it as a rule. More data cures the first kind and not the second.

**The idea.** Train with cross-validation so that every row gets a prediction from a model that has **not** seen it (out-of-fold probabilities, as in Module 1.6). If the label says "refund" and the model says "delivery problem" with 97% confidence, one of them is wrong. Look at the row.

**A fair bar for each class.** Models are naturally surer about some classes than others. *Confident learning* handles this by giving each class its own threshold: the average confidence for that class among the rows labelled with it. A row is suspicious when a different class clears its own bar. You implement this in Exercise E03. The open-source library cleanlab provides a mature version.

**Suspicious is not the same as wrong.** Some flagged rows are rare but correct, and these are often your most valuable examples. Let a person decide, do not show them the old label first, and keep a log of what changed and why. Deleting every flagged row removes the hard cases and gives you a model that is excellent on easy ones.

**Start with the test set.** A wrong label in training slightly confuses the model. A wrong label in the test set gives you the wrong decision about which model to ship. If you can only afford to clean one part, clean the validation and test sets.

**Where to spend the next label.** If you can label 500 more rows, random rows are a safe default. *Active learning* picks the rows the model is least sure about, which often helps more per label, but the result is no longer a fair sample. So never use rows chosen this way as a test set.

**When the method fails.** If the noise is systematic, the model has learned the same wrong rule and agrees with the labels. If the model is weak, it flags hard rows rather than wrong ones. Reading a random sample of 100 rows yourself is still the best hour you can spend.

## Technical example

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict

rng = np.random.default_rng(4)
n, d = 4000, 10
w = rng.normal(size=(d, 3))
X = rng.normal(size=(n + 3000, d))
truth = np.argmax(X @ w + rng.gumbel(scale=0.5, size=(len(X), 3)), axis=1)
Xtr, Xte, clean, yte = X[:n], X[n:], truth[:n], truth[n:]

noisy = clean.copy()
wrong = rng.random(n) < np.where(clean == 0, 0.35, 0.05)          # class 0 is often mislabelled as class 1
noisy[wrong] = np.where(clean[wrong] == 0, 1, 0)
print("share of wrong labels:", round(wrong.mean(), 3))

def test_score(X_, y_):
    return RandomForestClassifier(300, min_samples_leaf=5, random_state=0, n_jobs=1).fit(X_, y_).score(Xte, yte)

p = cross_val_predict(LogisticRegression(), Xtr, noisy, cv=5, method="predict_proba")
bar = np.array([p[noisy == j, j].mean() for j in range(3)])
sure = np.where(p >= bar, p, -1)
flag = np.flatnonzero((sure.max(1) >= 0) & (sure.argmax(1) != noisy))
flag = flag[np.argsort(p[flag, noisy[flag]])]
top = flag[:400]
print("precision of the first 400 flagged rows:", round(wrong[top].mean(), 3), "  picking at random:", round(wrong.mean(), 3))

fixed = noisy.copy()
fixed[top] = clean[top]                                            # an expert re-labels only these 400
random_rows = rng.choice(n, 400, replace=False)
fixed_random = noisy.copy()
fixed_random[random_rows] = clean[random_rows]
print("test accuracy, noisy labels:       ", round(test_score(Xtr, noisy), 3))
print("test accuracy, 400 random reviewed:", round(test_score(Xtr, fixed_random), 3))
print("test accuracy, 400 flagged reviewed:", round(test_score(Xtr, fixed), 3))
print("test accuracy, all labels clean:   ", round(test_score(Xtr, clean), 3))
```

Running it prints:

```text
share of wrong labels: 0.152
precision of the first 400 flagged rows: 0.782   picking at random: 0.152
test accuracy, noisy labels:        0.762
test accuracy, 400 random reviewed: 0.791
test accuracy, 400 flagged reviewed: 0.817
test accuracy, all labels clean:    0.846
```

Here 15.2% of the training labels were spoiled on purpose, mostly by calling class 0 "class 1". Of the first 400 rows the method flags, 78.2% really are wrong, against 15.2% if you picked rows at random, so a reviewer finds about five times as many errors per hour. Now compare what the same 400 reviews buy. With the noisy labels the test accuracy is 0.762. Reviewing 400 random rows gives 0.791. Reviewing the 400 flagged rows gives 0.817, close to two thirds of the way to the 0.846 you would get with perfect labels. Each figure comes from one training run, so treat small differences with care (Module 1.4), but the direction is clear. Notice what did not change: the algorithm.

## Real-life scenario

A support team wants a bigger model because ticket routing is stuck at 79%. An engineer runs the check above, and an agent reviews 300 flagged tickets in one afternoon. Two hundred are wrong, and most share one cause: when a new "delivery" category was introduced last year, old tickets kept their old label. What if they had bought the bigger model? It would have learned the outdated labels more faithfully. The team re-labels the old tickets with one rule, routing rises to 86%, and they write down the date on which the categories changed.

## Common mistakes

- Using probabilities from a model that trained on the same rows.
- Deleting flagged rows automatically instead of reviewing them.
- Cleaning the training set and leaving errors in the test set.
- Fixing labels by hand with no record of what was changed.
- Building a test set from rows chosen by active learning.

## Check yourself

1. Why must the probabilities be out-of-fold?
2. Why does each class get its own confidence bar?
3. What if everyone labels sarcastic praise as "positive"? Will this method find it? What would?
4. You have budget to clean either 2,000 training rows or all 500 test rows. Which do you choose, and why?

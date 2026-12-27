---
id: c01
title: What a model learns, and the wall between train and test
minutes: 50
---

## Concept

A machine learning model is a program that is not written, but *fitted*. You show it examples, each a set of numbers (the **features**) and an answer (the **label**), and it adjusts itself until it tends to give the right answer. Then you hope it gives good answers on examples it never saw. A spam filter sees features of an email and learns the label "spam" or "not spam". An intrusion detector sees features of a connection and learns "attack" or "normal".

The single most important idea in the whole field is also the simplest: you must keep some examples hidden from the model while it learns, and only use them to test it afterwards. These are the **training set** and the **test set**. If the model has seen the test answers during learning, then testing it tells you nothing, the way an exam tells you nothing if the student had the answer key. A model that has peeked will look brilliant and fail the moment it meets the real world.

## Deep dive

Why keep them apart so strictly? Because the job is not to remember the examples; it is to **generalise** to new ones. The only honest measure of generalisation is performance on data the model has never touched. The moment any information crosses from test to train, the measure is poisoned. This crossing is called a **leak**, and leaks are the commonest reason a model that looked perfect in a notebook is useless in production.

Leaks hide in small places:

- The obvious one: the same row in both sets.
- The same *person* in both sets, under different rows. If you are predicting whether a customer will churn and the same customer appears in train and test, the model can learn that customer rather than the pattern.
- Using the *whole* dataset to decide something (the average to subtract, the columns to keep) before splitting. The test set helped shape the model, so it is no longer unseen. You will meet this exact trap in lesson 3.
- Time. If the data has an order in time, training on the future to predict the past is a leak that cannot happen in real life.

The defence is a discipline: **split first, with a fixed seed so the split is repeatable, and let nothing learned after the split look at the test set until the very end.** A seed is just a number that makes the "random" shuffle come out the same way every time, so you and a colleague get the identical split and can compare results.

## Technical example

Here is a split you can repeat, by hand. A seed makes it deterministic; the two sets never overlap.

```python
import random

def split(n, test_fraction, seed):
    order = list(range(n))
    random.Random(seed).shuffle(order)        # a private generator, so the seed fully controls it
    cut = round(n * (1 - test_fraction))
    return sorted(order[:cut]), sorted(order[cut:])

train, test = split(10, test_fraction=0.3, seed=42)
print("train:", train)
print("test: ", test)
print("overlap:", set(train) & set(test))
print("same split again:", split(10, 0.3, 42) == (train, test))
```

It prints:

```text
train: [2, 3, 5, 6, 7, 8, 9]
test:  [0, 1, 4]
overlap: set()
same split again: True
```

No index is in both sets, and the seed makes the split identical every run, so a result can be reproduced. Exercise E01 is this, made solid.

## Real-life scenario

A team builds a model to flag fraudulent transactions. In the notebook it catches 99% of fraud. In production it catches almost none. The cause: they computed the "average transaction size" over the entire dataset and fed it in as a feature, before splitting. That average quietly carried information about the test transactions into training. The model leaned on a number it would never truly have at decision time.

*What if they had split first and computed the average on the training set only?* The notebook score would have been lower and honest, and it would have matched production, so they would have trusted it and known there was still work to do.

*What if the same card number appeared in both train and test?* The model could memorise "this card is fine" instead of learning what fraud looks like, and the test score would flatter a model that learned nothing general.

## Common mistakes

- Measuring the model on data it trained on, and believing the number.
- Splitting by row but letting the same person or card fall into both sets.
- Deciding anything (averages, which columns to keep) on the full data before the split.
- Training on the future to predict the past when the data is ordered in time.
- Not fixing a seed, so the split, and the result, cannot be reproduced.

## Check yourself

1. In one sentence, why must the test set stay unseen during training?
2. Give two kinds of leak that are not "the same row in both sets".
3. What does a seed do, and why does a reproducible split matter?
4. A model scores 99% in the notebook and 10% in production. Name the first thing you would suspect.
5. Why is computing a feature over the whole dataset before splitting a leak?

## Sources

Composed from the scikit-learn documentation on cross-validation and data leakage, Google's Machine Learning Crash Course, and StatQuest's introduction to machine learning.

---
id: c01
title: Vectors, matrices and shapes
minutes: 45
---

## In plain words

A vector is one line of a delivery record: distance, number of stops, weight, always in the same order. A matrix is a whole stack of those lines, one line per delivery. Multiplying by a matrix of weights is like applying a price list to every record at once: each answer is a weighted sum of the numbers on that line. The shapes tell you whether the pieces fit, like checking that the price list has one price for every column of the record. The one thing to remember: the two inside sizes must match, and the two outside sizes give the size of the answer.

## Concept

A **vector** is an ordered list of numbers: the 5 features of a delivery order, or the 768 numbers that represent a sentence. A **matrix** is a grid of numbers with rows and columns. A dataset of 1,000 orders with 5 features each is a `(1000, 5)` matrix: one row per order, one column per feature.

The operation you will meet most often in AI is the **matrix product**. A **linear layer**, the building block of every neural network, is just `X @ W + b`: multiply the data by a matrix of weights and add a bias. If you can read shapes fluently, you can read almost any model's code.

## Deep dive

**Dot product.** For two vectors of the same length, multiply entry by entry and add: `[1, 2, 3] · [4, 5, 6] = 4 + 10 + 18 = 32`. It measures how much two vectors point the same way; scaled, it becomes *cosine similarity*, the standard way to compare embeddings in retrieval (Phase 4).

**Matrix product and the shape rule.** `A @ B` is defined when A's number of columns equals B's number of rows. If `A` is `(n, d)` and `B` is `(d, k)`, the result is `(n, k)`: entry `[i, j]` is the dot product of row `i` of A with column `j` of B. The inner dimensions (`d`) must match and then disappear. Write shapes next to every operation until it is a reflex: `(1000, 5) @ (5, 3) -> (1000, 3)`.

**What a linear layer means.** Each of the `k` output columns of `W` holds one set of weights that combines the `d` input features into one number. With `k = 3` you compute three scores (say cost, time and risk) from the same 5 features, for all 1,000 orders at once. Stacking such layers with non-linear functions between them gives a neural network.

**Order matters.** `A @ B` is not `B @ A`; often one of them is not even defined. Matrix multiplication is associative `(A @ B) @ C = A @ (B @ C)` but not commutative.

**Transpose.** `A.T` swaps rows and columns, turning `(n, d)` into `(d, n)`. You will use it constantly, for example to compute all pairwise similarities with `E @ E.T`.

**Common sources of error.** Mixing up `(n,)` and `(n, 1)`, forgetting that `*` is element-wise while `@` is the matrix product, and silent broadcasting (see M0.1) when a shape you did not intend happens to be valid.

## Technical example

```python
import numpy as np

X = np.random.default_rng(0).normal(size=(1000, 5))   # 1000 orders, 5 features
W = np.random.default_rng(1).normal(size=(5, 3))      # 3 output scores
b = np.zeros(3)

scores = X @ W + b            # (1000,5) @ (5,3) -> (1000,3); b broadcasts over rows
print(scores.shape)           # (1000, 3)

u = np.array([1.0, 2.0, 3.0]); v = np.array([4.0, 5.0, 6.0])
print(u @ v)                  # dot product: 32.0
cos = u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
```

## Real-life scenario

A logistics start-up scores each delivery request on three things: expected cost, expected time and risk of failure. A developer writes `scores = W @ X` instead of `X @ W` and, because they test with a 5-order sample and 5 features, the shapes happen to be valid and the code runs. The numbers are nonsense and nobody notices for a week until drivers are sent on the wrong routes.

*What would have caught it?* A one-line assertion that the output has shape `(n_orders, 3)` and a test with a non-square sample (7 orders, 5 features), which makes the swap fail immediately. Exercise E01 trains exactly this habit.

*What if you never write the shapes down?* You will meet this problem again in Phase 2, in a network with twelve layers, where one wrong transpose produces a loss that does not decrease and no error message. Learning to read shapes now saves days of debugging later.

## Common mistakes

- Testing with square shapes, which hide transposition bugs.
- Using `*` when you meant `@`.
- Forgetting that `b` must have shape `(k,)` to broadcast over rows.
- Not writing shapes in comments.

## Check yourself

1. What is the shape of `(32, 10) @ (10, 4)`? What is `(10, 4) @ (32, 10)`?
2. How many numbers does a linear layer from 5 inputs to 3 outputs have (weights and bias)?
3. Why is the dot product useful for comparing two embeddings?
4. What is the difference between `*` and `@` for arrays?

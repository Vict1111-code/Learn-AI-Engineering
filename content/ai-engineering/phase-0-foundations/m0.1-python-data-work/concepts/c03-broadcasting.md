---
id: c03
title: Broadcasting
minutes: 40
---

## In plain words

Imagine a caterer with a list of dishes and a list of tables. To fill in a chart of every dish at every table, nobody writes the dish list out again for each table; you let the one list stretch across. Broadcasting is NumPy doing that stretching for you, without making copies. It lines the two sizes up from the right, and only a size of 1 is allowed to stretch. The one thing to remember: write the two shapes one above the other before you trust the answer.

## Concept

Broadcasting is the set of rules NumPy uses to combine arrays of different shapes in one operation. In the simplest case you multiply an array by a single number: the number is treated as if it were stretched to the shape of the array. The stretching is only conceptual; NumPy does not actually make copies, so broadcasting is also efficient.

Broadcasting matters far beyond NumPy. Every deep learning framework uses the same rules, so a shape bug you cannot read here will hurt you again in PyTorch.

## Deep dive

**The rule.** When NumPy operates on two arrays, it compares their shapes element by element, starting from the trailing (last) dimension and working backwards. Two dimensions are compatible when they are equal, or when one of them is 1. If the arrays have different numbers of dimensions, the shorter shape is padded with 1s on the left. If any pair is incompatible, NumPy raises `ValueError: operands could not be broadcast together`.

Work an example by writing shapes under each other, right-aligned:

```
A      (4, 3)
B         (3,)   -> padded to (1, 3)
result (4, 3)
```

The trailing dimensions are `3` and `3`, which match. The next pair is `4` and the padded `1`, so the `1` is stretched to `4`. Compatible.

```
A      (4, 3)
B      (4,)      -> padded to (1, 4)
```

Now the trailing dimensions are `3` and `4`, which differ and neither is 1. This fails. The usual fix is to give `B` an explicit column shape, `B[:, np.newaxis]` with shape `(4, 1)`. Then `(4, 3)` and `(4, 1)` broadcast to `(4, 3)`, and each row of `A` is combined with one value of `B`.

**Outer operations.** Broadcasting a column against a row produces a full table: shapes `(m, 1)` and `(1, n)` give `(m, n)`. This is how you compute every pairwise difference or a multiplication table without a double loop.

**When to be careful.** Broadcasting can hide mistakes. If you accidentally combine shapes `(n,)` and `(n, 1)` you silently get an `(n, n)` array instead of an error, and the memory use explodes. Get into the habit of checking `.shape` of results.

## Technical example

```python
import numpy as np

scores = np.array([[70.0, 80.0, 90.0],
                   [60.0, 65.0, 95.0],
                   [88.0, 92.0, 79.0],
                   [55.0, 70.0, 60.0]])        # (4 students, 3 exams)

col_means = scores.mean(axis=0)                # shape (3,)
centered = scores - col_means                  # (4,3) - (3,) -> (4,3)

row_means = scores.mean(axis=1)                # shape (4,)
# scores - row_means would FAIL: (4,3) vs (4,)
centered_rows = scores - row_means[:, np.newaxis]   # (4,3) - (4,1) -> (4,3)

a = np.arange(3)                  # [0 1 2]
b = np.arange(4)[:, np.newaxis]   # shape (4, 1)
print(a + b)                      # shape (4, 3): every pair sum
```

## Real-life scenario

An online seller in Lagos keeps a table of product prices in naira for 1,000 products and wants the price in three currencies. She has a vector of three exchange rates. If the prices are stored as shape `(1000, 1)` and the rates as shape `(3,)`, then `prices * rates` broadcasts to `(1000, 3)`: every product against every rate, with no loops.

What if she stores the prices as a flat `(1000,)` array by mistake? Then `(1000,)` against `(3,)` is incompatible and NumPy raises an error. That error is her friend. The dangerous case is a square table: if she had exactly three products and a flat `(3,)` price array, the multiplication would silently do the wrong thing, pairing each price with one rate instead of every price with every rate. Same code, no error, wrong report. This is why you reason about shapes before you run.

## Common mistakes

- Subtracting row means with shape `(n,)` from an `(n, m)` array instead of reshaping to `(n, 1)`.
- Getting an accidental `(n, n)` result from `(n,)` combined with `(n, 1)`.
- Assuming that a shape error means NumPy is "broken". It is almost always telling you that your idea of the shapes is wrong.
- Forgetting that `keepdims=True` on reductions keeps the reduced axis as size 1, which is the cleanest way to set up later broadcasting.

## Check yourself

1. Will shapes `(5, 1, 4)` and `(3, 1)` broadcast? What is the result shape?
2. Write the shape comparison for `(8,)` and `(8, 1)`. What is the result shape and why is it risky?
3. How do you subtract each row's mean from a 2-D array in one line?
4. What does `keepdims=True` do, and why does it help broadcasting?

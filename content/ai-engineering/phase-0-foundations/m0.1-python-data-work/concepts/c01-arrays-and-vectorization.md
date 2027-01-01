---
id: c01
title: Arrays and vectorization
minutes: 35
---

## In plain words

Picture two shops changing their prices. In the first, a worker walks along the shelf and rewrites every price tag by hand, one at a time. In the second, the owner prints a new price list with one rule for the whole shelf. A Python list is the first shop: every item can be something different, so Python has to stop and look at each one. A NumPy array is the second: every slot holds the same kind of number, side by side, so one instruction can run over all of them very fast. The one thing to remember: when you are about to write a loop over numbers, ask whether one line on the whole array would do the job.

## Concept

A Python list is a flexible container: each slot holds a pointer to a full Python object, and the objects can be different types. A NumPy array (`ndarray`) is the opposite. It is a fixed block of memory in which every element has the same type (the `dtype`) and the elements sit next to each other. That one design choice is the reason NumPy is fast.

Three attributes describe every array: its `shape` (the length along each axis, such as `(4, 3)` for 4 rows and 3 columns), its `dtype` (such as `float64` or `int32`) and its number of dimensions `ndim`. When you learn to read shapes, most array bugs become easy to find.

**Vectorization** means writing one operation that applies to a whole array instead of looping over its elements in Python. `a * 2` doubles every element. The loop still happens, but it runs in compiled C code over contiguous memory, not in the Python interpreter, which has to look up types and objects at every step.

## Deep dive

Why does a loop in Python cost so much? On every iteration the interpreter fetches an object, checks its type, finds the right `+` implementation and allocates a result object. NumPy checks the dtype once, then runs a tight compiled loop. For large arrays the difference is typically one to two orders of magnitude, so a job that takes a minute in plain Python can take a second.

Be careful about dtypes. An `int8` array holds values from -128 to 127 and wraps around silently on overflow. A `float32` array keeps about 7 decimal digits of precision, while `float64` keeps about 15. Mixing types follows "upcasting" rules: an int array plus a float array gives a float array. Machine learning code often uses `float32` to halve memory, so you need to know what you are giving up.

Know the difference between a **view** and a **copy**. Basic slicing (`a[1:4]`) returns a view onto the same memory, so writing into the slice changes the original. Fancy indexing and boolean masks return copies. If you want to be safe, call `.copy()` explicitly.

Useful reductions take an `axis` argument. For an array of shape `(rows, columns)`, `a.sum(axis=0)` collapses the rows and gives one value per column, and `a.sum(axis=1)` collapses the columns and gives one value per row. A reliable memory trick: the axis you name is the axis that disappears from the shape.

## Technical example

```python
import numpy as np

prices = np.array([1200.0, 850.5, 430.0, 99.99])   # shape (4,), dtype float64

# Loop version
with_vat = []
for p in prices:
    with_vat.append(p * 1.075)

# Vectorized version: same result, one line, runs in C
with_vat = prices * 1.075

grid = np.arange(12).reshape(3, 4)    # shape (3, 4)
print(grid.sum(axis=0))               # shape (4,)  -> sum of each column
print(grid.sum(axis=1))               # shape (3,)  -> sum of each row

small = np.array([100, 120, 127], dtype=np.int8)
print(small + 10)                     # wraps around: overflow does not raise an error
```

Notice that `grid.sum(axis=0)` has shape `(4,)`: the axis you reduce disappears.

## Real-life scenario

A provision shop owner records the price of 50,000 items across several branches and wants to add a 7.5% tax and round to the nearest naira. A Python loop over 50,000 prices is fine once, but when the same calculation has to run for every branch, every product and every day for a year, the wasted time adds up and the report takes minutes instead of seconds.

What if the owner stores the prices in a list of mixed types, where some entries are strings like `"1,200"`? A list accepts that quietly and the loop crashes halfway. A NumPy array refuses to mix types silently: it either converts everything to strings or raises an error, which forces you to clean the data first. That strictness is a feature, because errors show up at the start of the pipeline, not in the final report.

## Common mistakes

- Looping over rows of an array out of habit. If you write `for x in arr`, ask whether a single array expression would do the job.
- Forgetting that slices are views, then modifying the original data by accident.
- Using `int8` or `int16` for large counts and overflowing without any warning.
- Confusing `axis=0` and `axis=1`. Print `.shape` of the result to check.

## Check yourself

1. What is the shape of `np.zeros((5, 3)).sum(axis=0)`? What about `axis=1`?
2. Why is `a * 2` faster than a Python loop that doubles each element?
3. When does `b = a[2:5]` give you a copy, and when does it give you a view?
4. What happens when you add `10` to an `int8` array holding `127`?

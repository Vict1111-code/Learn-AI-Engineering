---
id: c02
title: Indexing, slicing and boolean masks
minutes: 30
---

## In plain words

Think of a teacher's class register. Slicing is saying "rows 3 to 10" or "only the maths column". A mask is a sheet of ticks and crosses laid over the register: you keep the ticked rows and drop the rest. You make the ticks by asking one question of the whole column at once, such as "did this student score above 50?". The one thing to remember: a mask is an if-statement for a whole array at once.

## Concept

Indexing is how you pick values out of an array. NumPy extends Python's slicing to many dimensions: `a[row, col]` picks one element, `a[1:3, :]` picks rows 1 and 2 and every column, and `a[:, 0]` picks the first column. A **boolean mask** is an array of `True` and `False` values with the same shape as the data; using it as an index keeps only the positions that are `True`.

Masks are the array version of an `if` statement inside a loop. Instead of asking "is this value above 100?" one value at a time, you ask the whole array at once and get back a mask.

## Deep dive

A comparison such as `a > 100` produces a boolean array. You can combine masks with `&` (and), `|` (or) and `~` (not). You must wrap each comparison in parentheses because of operator precedence: `(a > 100) & (a < 500)`. Using the Python keywords `and` and `or` on arrays raises an error, because Python cannot decide whether a whole array is "true".

Three patterns cover most data work:

1. **Filter**: `a[a > 0]` returns only the positive values, as a new 1-D array.
2. **Replace**: `a[a < 0] = 0` writes into the original array wherever the mask is true.
3. **Choose between two values**: `np.where(mask, x, y)` returns `x` where the mask is true and `y` elsewhere, producing a new array of the same shape.

Counting is a free bonus: `True` counts as 1, so `(a > 100).sum()` is the number of matches and `(a > 100).mean()` is the fraction of matches.

Fancy indexing lets you pass a list of positions, `a[[0, 3, 5]]`, to pick or reorder rows. Combined with `np.argsort`, it is how you sort one array by the values of another.

For missing data, NumPy uses `np.nan` for floats. Remember that `nan == nan` is `False`; use `np.isnan(a)` to find missing values, and functions like `np.nanmean` to ignore them.

## Technical example

```python
import numpy as np

sales = np.array([120.0, -5.0, 340.0, 0.0, 87.5, np.nan, 410.0])

valid = ~np.isnan(sales) & (sales > 0)      # mask of real, positive sales
print(sales[valid])                         # [120.  340.  87.5 410.]
print(valid.sum(), "valid out of", sales.size)

cleaned = np.where(np.isnan(sales), 0.0, sales)   # replace missing with 0
cleaned[cleaned < 0] = 0.0                        # clip negatives in place

order = np.argsort(sales[valid])[::-1]            # positions from largest to smallest
top_two = sales[valid][order][:2]
print(top_two)                                    # [410. 340.]
```

## Real-life scenario

A delivery company logs the weight of each parcel in kilograms. A scale fault sometimes records `0` or a negative number, and missing weights are stored as `nan`. If the analyst takes the average weight without filtering, one `nan` turns the whole result into `nan`, and the zeros drag the average down so that pricing looks too cheap.

With a mask the analyst keeps only the believable readings and reports both the average and how many readings were thrown away. Throwing data away without counting it is the real danger: if suddenly 30% of readings are rejected, that is a sensor problem the business should hear about, not a number to hide.

*What if the analyst skips the mask and averages everything?* One `nan` turns the whole average into `nan`, and the zero readings pull the true average down, so the pricing table quotes parcels too cheaply. Every wrongly cheap quote is lost money, and nobody can see why because the code "ran fine".

## Common mistakes

- Writing `a > 1 & a < 5` without parentheses, which compares in the wrong order and raises an error.
- Using `and` or `or` with arrays.
- Expecting `nan == nan` to be true.
- Assuming a boolean mask returns a view. It returns a copy, so changing the result does not change the original.

## Check yourself

1. Write one line that counts how many values in `a` are between 10 and 20 inclusive.
2. What is the difference between `a[a < 0] = 0` and `np.where(a < 0, 0, a)`?
3. Why does `np.mean([1.0, np.nan])` return `nan`, and what would you use instead?
4. How would you get the three largest values of an array without sorting it by hand?

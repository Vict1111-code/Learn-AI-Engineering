# E04. A gate that bad data cannot pass
**Scenario.** Every night a file of orders arrives and a model is retrained. One night a supplier starts sending prices in kobo instead of naira. Nothing crashes. The model learns nonsense and nobody notices for a week. You will write the gate that would have stopped it.

**Task.** Rows are dictionaries. Implement:

- `check_rows(rows, rules)`: `rules` maps a column to a dict that may contain `"type"` (a Python type or tuple of types), `"min"`, `"max"`, `"allowed"` (a set) and `"required"` (default `True`). Return a list of `(row_number, column, problem)` in row order, then rule order, with at most one problem per cell, tested in this order:
  1. `"missing"`: the key is absent, or the value is `None` or `nan`. Report it only when required; skip the other tests either way.
  2. `"type"`: not an instance of the type. `True` and `False` do **not** count as numbers, unless `bool` is the type you asked for.
  3. `"range"`: below `min` or above `max`.
  4. `"allowed"`: not in the allowed set.
- `duplicates_across(train, test, keys)`: the sorted row numbers in `test` whose values for `keys` also appear in `train`. Text is compared after `.strip().lower()`.
- `median_shift(old, new, max_ratio=2.0)`: `True` if the median changed by more than that factor in **either** direction. Raise `ValueError` if a list is empty or a median is not positive.

**What if** you only checked types? A price in kobo is still a number. The shift check is what catches it: the median is suddenly 100 times larger.

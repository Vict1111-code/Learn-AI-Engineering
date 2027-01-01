# E06. Folds that keep families together

**Scenario.** Your golden set for Kora Home is small, so instead of one dev split you want to rotate: tune on part of it, check on the rest, and repeat, as cross-validation does. But many cases come in **families**: "where is my order O-3412" and "where my order O-3555 dey" are the same question in other words. Plain folds of consecutive cases put members of one family on both sides, and a prompt tuned on one member looks good on its twin. You write plain folds first, then folds that never split a family, and a check that finds the leaks.

Only the Python standard library is needed.

**Task.** In `solution.py`. Positions count from 0.

- `kfold_indices(n, k)`: split positions `0 .. n-1` into `k` folds of consecutive positions, without shuffling. The first `n % k` folds have `n // k + 1` positions, the others `n // k`. Return a list of `(train, test)` pairs of sorted lists, one per fold, where `test` is the fold and `train` is every other position. Raise `ValueError` unless `2 <= k <= n`.
- `group_kfold(groups, k)`: `groups[i]` is the family of case `i`. Go through the families from largest to smallest (ties by name as text) and put each whole family into the fold that has the fewest cases so far (ties: the lowest fold number). Return `(train, test)` pairs of sorted position lists, fold 0 first. Raise `ValueError` unless `2 <= k <=` the number of families.
- `leaks(folds, groups)`: for each fold, the sorted list (by name as text) of families that appear in both its train and its test positions.

**Why this is a piece of the project.** The project's dataset must have honest splits. This is the same rule as "keep each family on one side" from lesson 4, made repeatable, so you can rotate your dev checks without fooling yourself.

**What if** one family holds half of all cases? Then one fold is half the dataset, and its score says mostly how you do on that one question. Split that family's cases more finely by meaning, or cap how many of its cases the golden set keeps.

**What if** you shuffle before the plain folds? The folds get more mixed, but families still land on both sides. Only grouping stops the leak.

*Adapted from the 01 Edu subject [Model selection methodology, exercise 1](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/model-selection-methodology), rewritten for this course.*

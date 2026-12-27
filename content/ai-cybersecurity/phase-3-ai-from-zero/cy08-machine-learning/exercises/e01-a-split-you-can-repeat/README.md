# E01. A split you can repeat

**Scenario.** Every honest result in this course starts with a clean split between training and test data, and a split you can reproduce (lesson 1). You will write it once and reuse it for the project.

**Task.** Write `split(n, test_fraction, seed)`.

- Return `(train, test)`: two sorted lists of integer indices from `0` to `n - 1`.
- The test set has `round(n * test_fraction)` indices; the train set has the rest.
- Which indices go where is decided by a **seeded shuffle**, so the same `seed` always gives the same split.
- The two lists never share an index, and together they cover every index exactly once.

**Hints.** Use a private generator, `random.Random(seed)`, and `.shuffle` a list of `range(n)`. Take the last `round(n * test_fraction)` as test and the rest as train, then sort each. A private generator (not the global `random`) is what makes the seed fully control the result.

**What if** you used the global `random.shuffle` with no seed? Two runs would give different splits, and nobody, including you, could reproduce a score. The seed is what makes a result checkable.

**This is a piece of the project.** You split your dataset with this before you train anything.

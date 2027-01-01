# E05. Copies that are not exact

**Scenario.** An electricity distributor in Kaduna has 40,000 support tickets for a classifier. Example 5 of this module showed the trap: zero exact duplicates, and yet the test score is inflated because copies of the same record sit on both sides of the split. Customers send the same complaint twice, in capitals, with "!!" at the end, or with one word changed. You need a check that finds **near** copies, and a way to put each family of copies together.

**Task.** Plain Python.

- `shingles(text, k=3)`: clean the text (lower case, every run of whitespace becomes one space, no space at the ends) and return the set of all pieces of `k` consecutive characters. A cleaned text of length `k` or less gives `{text}`; an empty one gives `set()`. Raise `ValueError` if `k < 1`.
- `jaccard(a, b)`: the size of the intersection divided by the size of the union. Two empty sets give `1.0`.
- `near_duplicate_pairs(texts, threshold=0.8, k=3)`: every pair `(i, j)` with `i < j` whose shingle sets have a Jaccard similarity of at least `threshold`, sorted.
- `duplicate_groups(n, pairs)`: a group number for each of the `n` rows. Rows joined by a pair are in the same group, **also through chains** (if 1 is like 3 and 3 is like 4, then 1, 3 and 4 are one group). The group number is the smallest row number in the group.

**Why this is a piece of the project.** Part C of the Support Ticket Label Audit asks you to keep copies from crossing the split. The groups you compute here are what E06 splits on.

**What if** you only remove exact duplicates? "My token did not load" and "MY TOKEN DID NOT LOAD!!" are different strings, so both stay, one in training and one in testing. The model is tested on a ticket it has already seen, and the score says more about memory than about skill.

**What if** you compare every pair of 40,000 tickets? That is 800 million pairs, too slow in a page and slow even on a laptop. Real systems first put texts into buckets with a trick called MinHash and only compare texts in the same bucket. The idea stays the same: shingles and Jaccard.

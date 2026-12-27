# E03. Leaks and duplicates: keep the test set honest

**Scenario.** Before every release, your eval script compares the test set with everything the system has seen: the dev set, the few-shot examples in the prompt and the FAQ entries in the retrieval index. It also removes near-duplicate questions from the test set, so ten copies of "where is my order" do not count ten times. You write that check.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `normalise(text)`: lower case; remove commas between digits when followed by exactly three digits (`50,000` becomes `50000`); replace every run of characters that are not letters or digits with one space; strip. Return the string.
- `shingles(text, k=3)`: the set of tuples of `k` consecutive words of `normalise(text)`. A text with fewer than `k` words gives one tuple of all its words; an empty text gives an empty set.
- `jaccard(a, b, k=3)`: size of the intersection over size of the union of the two shingle sets; `0.0` if both are empty.
- `find_leaks(test, seen, threshold=0.8, k=3)`: `test` and `seen` are lists of dicts with `"id"` and `"text"`. Return a list of `(test_id, seen_id, score)` for every test case whose best match in `seen` scores at least `threshold`, with the best match's id (the first one on ties) and the score rounded to 3 places, in test order.
- `dedupe(cases, threshold=0.8, k=3)`: keep a case unless it scores at least `threshold` against a case already **kept**; return `(kept, dropped)` where `dropped` is a list of `(dropped_id, kept_id)`.

**What if** you only checked for exact matches? "Is delivery free above 50,000 naira?" and "is delivery free above 50000 naira??" are the same question to a model and different strings to `==`.

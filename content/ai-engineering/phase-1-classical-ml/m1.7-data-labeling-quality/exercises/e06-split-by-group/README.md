# E06. Split by plant, not by photo

**Scenario.** A crop-disease start-up in Jos has 3,000 photos of cassava leaves, but only 250 plants: each plant was photographed up to twelve times. A random split by photo puts pictures of the same plant on both sides, and the model learns to recognise plants instead of diseases (Example 5: 0.95 in the lab, 0.633 when the copies are kept together). The fix is to split by **group**: every photo of a plant goes to the same side. You will write that split, a check that it holds, and the rule that production systems use so that a customer never changes side when new data arrives.

**Task.** Plain Python (`random`, `hashlib`).

- `group_split(groups, test_share, seed=0)`: `groups` gives a group name per row. Sort the distinct names (by `str`), shuffle them with `random.Random(seed).shuffle`, then take whole groups in that order into the test set until it holds **at least** `test_share * len(groups)` rows. Return `(train_rows, test_rows)`, both sorted lists of row numbers. Raise `ValueError` unless `0 < test_share < 1`.
- `leaks(groups, train, test)`: the sorted list of group names that have rows on both sides. An empty list means the split is clean.
- `hash_side(key, test_percent)`: `"test"` if `int(md5(str(key)).hexdigest(), 16) % 100 < test_percent`, otherwise `"train"`. The same key always gets the same side, on every computer and every day. Raise `ValueError` unless `0 <= test_percent <= 100`.

**Why this is a piece of the project.** Part C of the Support Ticket Label Audit asks you to keep duplicates from crossing the split. Use the groups from E05 as `groups`, and add `leaks(...) == []` to your tests.

**What if** you used Python's built-in `hash()` instead of md5? It changes between runs for text (Python randomises it on purpose), so a customer could be in the test set today and in the training set tomorrow, and your "unseen" test set slowly fills with seen customers.

**What if** one group is huge, say a farm that sent 900 photos? A split by group can then miss the test share by a lot. Look at the largest groups before you split, and report the real share you got.

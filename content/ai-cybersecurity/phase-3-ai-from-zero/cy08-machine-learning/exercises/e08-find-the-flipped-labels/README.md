# E08. Find the flipped labels

**Scenario.** A batch of labels comes back from an outside source, and you suspect some were changed (lesson 6). You compare it against the trusted record you kept when the data was collected, and report exactly which rows disagree.

**Task.** Write `flipped(trusted, received)`, two equal-length lists of labels.

- Return the sorted list of indices where `trusted[i] != received[i]`.
- If the lists are different lengths, raise `ValueError` (you cannot compare them).

**Hints.** Check the lengths first. Then walk the pairs with `enumerate(zip(trusted, received))` and keep the indices that differ. The result is naturally in order.

**What if** you reported the rows where `received` is `1` instead of the rows that changed? You would flag ordinary attack labels as tampering and miss the real flips. Poisoning is a *disagreement with the trusted record*, not a value on its own.

**This is a piece of the project.** You run this against your training labels before you trust them.

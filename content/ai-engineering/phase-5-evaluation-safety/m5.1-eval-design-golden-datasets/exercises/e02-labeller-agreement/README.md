# E02. Labeller agreement: is the guideline working?

**Scenario.** Two support agents labelled the same 60 assistant answers as `correct`, `partial` or `wrong` using your new labelling guide. Before anyone labels the other 400, you check whether they actually agree, which labels they confuse, and which cases to discuss at the next guideline meeting.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `observed_agreement(a, b)`: the share of positions where the two label lists are equal. Raise `ValueError` if the lists differ in length or are empty.
- `cohen_kappa(a, b)`: `(po - pe) / (1 - pe)`, where `po` is observed agreement and `pe = sum over labels of (share of a with that label) * (share of b with that label)`, over all labels used by either. If `pe == 1` (both always give the same single label), return `1.0`. Round to 4 places.
- `confusions(a, b)`: a dict from `(label_a, label_b)` to count, for the positions where they **differ** only.
- `to_discuss(ids, a, b, order=("correct", "partial", "wrong"))`: the ids where the labels differ, sorted so that the widest disagreements come first (the distance between the two labels' positions in `order`, largest first), ties in original order.
- `verdict(kappa)`: `"strong"` for 0.8 or more, `"good"` for 0.6 or more, `"moderate"` for 0.4 or more, otherwise `"weak"`.

**What if** you only looked at observed agreement? If both labellers mark 90% of answers `correct`, they agree on about 82% of answers by chance alone, so an agreement of 84% would look excellent while the guideline teaches them almost nothing.

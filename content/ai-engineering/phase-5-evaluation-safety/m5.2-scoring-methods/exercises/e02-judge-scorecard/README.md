# E02. Judge scorecard: can you trust the judge?

**Scenario.** You built an LLM judge for "does the answer state the current refund policy correctly?". An expert labelled 120 answers. Before the judge's numbers go on a dashboard, you score the judge against the expert, list the disagreements to read, and correct the judge's pass rate on unlabelled production traffic.

"Pass" is the positive class. Labels and verdicts are `1` (pass) or `0` (fail). Only the Python standard library is needed.

**Task.** In `solution.py`:

- `scorecard(human, judge)`: a dict with `tpr` (judge passes among human passes), `tnr` (judge fails among human fails), `precision` (human passes among judge passes) and `accuracy`, each rounded to 3 places. Raise `ValueError` if the lists differ in length, are empty, or there is no human pass or no human fail. If the judge never passes anything, `precision` is `0.0`.
- `disagreements(ids, human, judge)`: a dict with `too_lenient` (ids the judge passed but the human failed) and `too_strict` (ids the judge failed but the human passed), each in the original order.
- `corrected_rate(observed, tpr, tnr)`: the Rogan–Gladen correction `(observed + tnr - 1) / (tpr + tnr - 1)`, clipped to `[0, 1]` and rounded to 3 places. Raise `ValueError` if `tpr + tnr <= 1` (the judge is no better than chance).
- `trustworthy(card, min_rate=0.8)`: `True` if both `tpr` and `tnr` are at least `min_rate`.

**What if** the judge always says pass on a set where 90% pass? Accuracy is 0.9 and looks fine; `tnr` is 0.0 and `trustworthy` is `False`.

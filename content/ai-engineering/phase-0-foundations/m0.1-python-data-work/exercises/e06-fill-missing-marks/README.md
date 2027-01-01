# E06. Fill a missing test from the next one

**Scenario.** St. Anne's Secondary School (invented) keeps two class tests per student in a NumPy array, one row per student. Students who were absent have `NaN` for that test. The school rule for the report card: use test 1, and if test 1 is missing, use test 2. The register has 1,400 students, so the form teacher wants it done in one step, not in a loop over students.

**Task.** In `solution.py` write two functions. Use masks and `np.where`; do not loop over rows.

1. `add_report_column(marks: np.ndarray) -> np.ndarray`. `marks` has shape `(n, 2)`: column 0 is test 1, column 1 is test 2. Return a **new** array of shape `(n, 3)`: the two original columns, then a third column that holds test 1 where it is present and test 2 where test 1 is `NaN`. If both are missing, the third column stays `NaN`. Do not change `marks`. If `marks` is not 2-D with exactly 2 columns, raise `ValueError`.
2. `count_still_missing(marks: np.ndarray) -> int` returns how many students have no mark in the new column (both tests missing), as a plain Python `int`.

**Why this is a piece of the project.** The sales cleaner has the same kind of rule: when one column is empty, a second column may stand in for it, and the report counts the rows that no rule could save. Here you practise the rule on one small array.

**What if** a student scored 0 on test 1? A zero is a real mark, not a missing one. `np.isnan` tells them apart; a test like `marks[:, 0] == 0` or `not value` would throw the real zero away and take test 2 instead.

**What if** you fill every gap with the class average? The report would look complete, but it would invent marks. Keep `NaN` where nothing is known, and count it.

*Adapted from the 01 Edu subject [NumPy, exercise 7](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/numpy), rewritten for this course.*

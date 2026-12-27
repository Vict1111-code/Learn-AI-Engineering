# E01. Answer checkers: code-based scoring

**Scenario.** Kora Home's support assistant answers policy questions. Before paying for a model judge, you build the cheap, exact checks: compare an answer with the reference after normalising it, give partial credit by word overlap, compare the numbers in it, and run the assertions that came out of last month's error analysis.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `normalise(text)`: lowercase; remove commas; remove every punctuation character except `.`; remove the words `a`, `an` and `the`; replace any `.` that is not between two digits with a space; collapse runs of spaces; strip. So `"The Ikeja store."` becomes `"ikeja store"` and `"N2,500.50"` becomes `"n2500.50"`.
- `exact(output, reference)`: `True` if the normalised texts are equal.
- `token_f1(output, reference)`: F1 of the word overlap of the normalised texts (each shared word counts as many times as it appears in both, the smaller count). `0.0` if nothing is shared or either is empty. Round to 3 places.
- `numbers(text)`: the numbers in the normalised text as floats, in order (`"7 to 10 days"` gives `[7.0, 10.0]`; digits inside words such as `n2500` count too, giving `2500.0`).
- `numbers_match(output, reference, rel_tol=0.0)`: `True` if every number in the reference appears in the output (within `rel_tol`, using `math.isclose`), and the output has no number that is absent from the reference. A reference with no numbers matches only an output with no numbers.
- `failed_checks(answer, checks)`: `checks` is a dict from name to a function `answer -> bool`. Return the sorted names of the checks that return `False`.

**What if** you only used `token_f1`? "Refunds take 3 to 5 days" scores 0.364 against "7 to 10 working days" because "to" and "days" match. `numbers_match` catches it.

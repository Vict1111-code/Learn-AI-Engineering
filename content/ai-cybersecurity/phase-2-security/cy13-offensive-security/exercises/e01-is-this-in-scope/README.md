# E01. Is this in scope?

**Scenario.** You have a signed scope for a test: a set of targets you may touch, and a date range you may touch them in. Everything else is out, by default. This is the check you run before every single action, because one target touched outside the line can turn a job into a crime (lesson 1).

**Task.** Write `in_scope(target, scope, day, start, end)`.

- `scope` is a set of allowed target names. `day`, `start`, `end` are ISO date strings like `"2027-01-15"`.
- Return `True` only if `target` is in `scope` **and** `start <= day <= end`.
- Unknown target, or a day before `start` or after `end`: return `False`. Closed by default.

**Hints.** ISO date strings compare correctly with `<=`, so you need no date library. Do the membership test and the range test, and both must hold.

**What if** you checked the target but not the date? Then a test run months after the agreement would pass your check and still be unauthorised. The date is part of the permission.

**This is a piece of the project.** Your assessment begins by writing down its scope and refusing to act outside it.

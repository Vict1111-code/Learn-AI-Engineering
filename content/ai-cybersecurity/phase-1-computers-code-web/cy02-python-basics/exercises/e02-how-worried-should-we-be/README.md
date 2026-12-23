# E02. How worried should we be?

**Scenario.** Your list has 30 addresses with failed logins. Most are tired staff. One is an attacker who is already inside. The person who reads the list must see the difference in one second.

**Task.** Write `verdict(failed, got_in, limit=5)`. It returns one of three texts:

- `"ACT NOW"`: at least `limit` failures, **and** the address got in.
- `"WATCH"`: at least `limit` failures, and it did not get in.
- `"ok"`: everything else.

`got_in` is `True` or `False`. `limit=5` means: if the caller does not say, use 5.

If `failed` is below 0, something is badly wrong with the program that called you. Raise a `ValueError` with a message that contains the number.

**Hints.** Put the most special case first. Test at the edge: 4, 5 and 6. To raise an error: `raise ValueError(f"...")`.

**What if** you checked `failed >= limit` first and returned `"WATCH"` at once? The attacker who got in would be marked "WATCH", and you would find him next week. The order of your conditions is a security decision.

**This is a piece of the project.** It fills the last column of your report.

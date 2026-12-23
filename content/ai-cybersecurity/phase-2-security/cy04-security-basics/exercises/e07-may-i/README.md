# E07. May I?

**Scenario.** You have a signed permission to test the clinic's computers for one week, at night, when nobody works. It is Thursday, 23:40. You are tired, and you type an address. One wrong number, and you scan the pharmacy next door.

You write the guard that stands before every tool in your project. It says no unless *everything* fits.

**Task.** Write `why_not(permission, address, when, action)`. It returns `None` if the action is allowed, and otherwise the **first** reason from this list, in this order:

| Reason | When |
| --- | --- |
| `"not an address"` | `address` is not a valid IP address |
| `"excluded"` | it is in `excluded` |
| `"not in the permission"` | it is in none of the `networks` |
| `"wrong day"` | the calendar day of `when` is before `first_day` or after `last_day` |
| `"wrong hour"` | the hour does not fit `hours` |
| `"wrong action"` | `action` is not in `actions` |

```text
permission = {
    "networks": ["192.168.1.0/28", "127.0.0.1"],
    "excluded": ["192.168.1.10", "192.168.1.12/30"],
    "first_day": "2027-01-04", "last_day": "2027-01-08",
    "hours": [20, 6],
    "actions": ["scan"],
}
```

- `when` is a `datetime`.
- `networks` and `excluded` can contain single addresses *and* networks.
- `hours: [20, 6]` means from 20:00 until just before 06:00, *over midnight*. `[9, 17]` means from 09:00 until just before 17:00. If both numbers are equal, the whole day is allowed.
- If any of the six keys is missing in the permission, raise a `ValueError` that names it. **Never guess what a permission means.**

**Hints.** `ip_network("192.168.1.10")` also works for a single address. Use `strict=False`, so that `192.168.1.10/28` is accepted too. `ip in network`. `ip_address` raises a `ValueError` for nonsense. For the hours: if `start < end`, use `start <= h < end`. If the time goes over midnight, use `h >= start or h < end`. `date.fromisoformat(...)`, `when.date()`, `when.hour`.

**What if** you looked at `networks` first and returned "allowed" as soon as one fits? Then the heart monitor at `192.168.1.10` is scanned, because it is *inside* the allowed network. Exclusions must win, always.

**What if** a key is missing and you simply continue? "No `excluded` in the file, so nothing is excluded." Perhaps. Or somebody wrote `exclude`. With permissions, ask.

**This is a piece of the project.** Your `scan_report.py` calls it for every host before it reports anything.

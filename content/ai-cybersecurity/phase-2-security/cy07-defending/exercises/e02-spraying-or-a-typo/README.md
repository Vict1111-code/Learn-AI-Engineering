# E02. Spraying, or a typo?

**Scenario.** Your parser from E01 turns jump-01's log into a list of logins. There are 75 failures in it. Emeka asks:
"Are we being attacked?" Some failures are Amaka, who types her password three times every Monday. Sixty are a loud
scanner that tries `root` again and again, and fails. And somewhere, quietly, one address tries one password against
many names, one name every minute or two, so that no account is ever locked. That is **password spraying**, and it is
the one that worked.

**Task.** Write `find_spraying(events, window=1800, min_users=5)`. `events` is a list of dictionaries as E01 makes them,
in any order. Return a list, sorted by address, with one dictionary for each address that sprayed:

```text
{"ip": "198.51.100.48", "users": 13, "succeeded": ["tunde"]}
```

- An address sprays when its **failures** name at least `min_users` **different** users within `window` seconds.
  The window slides: any stretch of 30 minutes counts, not only the clock's half hours.
- `users` is the number of different names in all its failures.
- `succeeded` lists, sorted, the names that this address then logged in with (`ok` is `True`), at or after its first
  failure. A login of the same name from another address does not count.
- Many failures for **one** name are not spraying, however many there are.

**Hints.** Group the failures by address. Turn the time into seconds once: `datetime.fromisoformat(t.replace("Z",
"+00:00")).timestamp()`. Sort, then move a start pointer forward while the window is longer than allowed, and count the
names between start and end with a set.

**What if** you counted failures instead of names? The scanner, with 60 failures for `root`, is reported, and the spray,
with 13 failures for 13 names, looks smaller. You chase the noise, and the account that fell stays open.

**What if** you used fixed half hours? A spray that starts at 22:20 and ends at 22:44 is split in two halves with
four names each, and is never seen. Attackers do not know your clock, but they are often slow on purpose.

**This is a piece of the project.** The first half of `hunt.py`.

# E08. A copy, or a hope?

**Scenario.** "We have a backup," says the nephew, "every night, since three years." You ask: "Has anybody ever restored it?" It becomes so quiet that you hear the server.

**The data.** `needs` says what Mrs. Bello decided: how many hours of work may be lost for each kind of data. `copies` is a list of all copies that exist:

```text
needs  = {"bookings": 24, "photos": 168}
copies = [{"of": "bookings", "place": "clinic", "medium": "disk", "connected": True, "made": "2027-01-18T02:00",
           "sha256": "9f86d0...", "restored": {"on": "2027-01-10T10:00", "sha256": "9f86d0..."}}, ...]
```

`place` is `"clinic"` or something else. `restored` is `None` if nobody ever tried. Its `sha256` is the hash of what came out. `now` is a `datetime`.

A copy is **good** if it is not older than the hours in `needs`, and does not come from the future (a wrong clock). Only good copies count, for all rules.

**Task.** `check(needs, copies, now)` returns the sorted list of `(name, problem)`:

| Problem | When |
| --- | --- |
| `no good copy` | there is not one good copy. Then this is the *only* problem for this name |
| `fewer than 3` | the original and the good copies together are fewer than 3 |
| `one kind of medium` | all good copies are on the same kind of medium |
| `nothing outside` | all good copies are in the `clinic` |
| `always connected` | every good copy is connected |
| `never tested` | no copy of this data was restored **correctly** in the last 90 days |

For `never tested`, *all* copies of this data count, also old ones. Correctly means: the hash of what came out is the same as the hash of the copy.

**Hints.** `datetime.fromisoformat(...)`, and `now - made` is a `timedelta` that you can compare: `timedelta(0) <= now - made <= timedelta(hours=...)`. Sets are short: `{c["medium"] for c in good}`. Watch out for `all(...)` with an empty list: it is `True`.

**What if** the copy is one hour too old? Then it is not good. Mrs. Bello said 24, and you both thought about it. Rules with "almost" are no rules.

**What if** `check` returns an empty list? Then you have good copies. You do *not* know how long it takes to work again with them. Only a real test with a clock tells you.

**This is a piece of the project.** The rule `backup`. And in part 5, you restore your own notes.

# E02. What did we forget?

**Scenario.** You have drawn the notes site: boxes, arrows, and trust boundaries. The drawing is good, and it is Friday evening. A tired human reads twelve arrows and nods. A program does not get tired.

**Task.** The drawing is data. `zones` says in which zone each place is. `flows` is the list of arrows:

```text
zones = {"browser": "internet", "app": "clinic", "notes.db": "clinic", "USB disk": "drawer"}
flows = [{"from": "browser", "to": "app", "data": "password", "protection": "scrypt, one message"}, ...]
```

Write two functions:

1. `unprotected(zones, flows)` returns the arrows that **cross a trust boundary** (the two ends are in different zones) and have **no protection**. Return a list of tuples `(from, to, data)`, in the order of `flows`. No protection means that `protection` is missing, is `None`, or contains only spaces.
2. `lonely(zones, flows)` returns a sorted list of the places that have **no arrow at all**. In a real system, nothing stands alone. A lonely box means that you forgot an arrow.

Both functions raise a `ValueError` that names the place if an arrow begins or ends at a place that is not in `zones`. *You cannot judge an arrow if you do not know where it goes.*

**Hints.** `flow.get("protection")` does not crash when the key is missing. A small helper function that checks the places keeps both functions short. For the second function, sets make it easy.

**What if** you simply skipped arrows to unknown places? Then the arrow "all patient files → Uncle Ben's computer" disappears from the report, *because* nobody knew what it is. The most dangerous arrow would be the quietest.

**This is a piece of the project.** There, you write such a list for your own site, and the self-check looks for the same gaps.

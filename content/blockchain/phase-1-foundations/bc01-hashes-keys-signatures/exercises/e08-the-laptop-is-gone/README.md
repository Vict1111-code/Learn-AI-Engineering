# E08. The laptop is gone

**Scenario.** Tuesday, 8:10. The window is broken, and the laptop with the signing key is gone. Mrs. Agbo looks at you. There are 214 graduates with honest certificates from this key. And from today, there is a man who can sign *anything*, with *any* date.

If you refuse the key, 214 people lose the proof of their work. If you accept it, the thief opens a shop. You need a third way: **the public list of issued certificates**.

**Task.** The registry looks like this:

```text
{"keys": [{"key": "aa…", "from": "2025-01-01", "until": "", "status": "active"}],
 "issued": {"BSA-1": "…fingerprint…"},
 "cancelled": ["BSA-7"]}
```

1. `replace_key(registry, stolen, new, day)` returns a **new** registry. In it, the stolen key has the status `"stolen"` and `until` is `day`. The new key stands at the end of the list, with `from` equal to `day`, no end, and the status `"active"`. The registry that you were given stays as it is. Raise a `ValueError` if `stolen` is not an active key, or if `new` is already in the list. *Nobody goes back to an old key.*
2. `judge(cert, registry)` returns one word. `cert` has `id`, `issued`, `sha256` and `key`, and its signature was already checked. Ask in this order:

| Answer | When |
| --- | --- |
| `"unknown key"` | the key is not in the list |
| `"cancelled"` | the ID is cancelled |
| `"not on the list"` | the key is stolen, and `issued` does not have this ID **with this fingerprint** |
| `"wrong time"` | the date is before `from` or after `until` (the last day still counts, and `""` means no end) |
| `"good"` | none of these |

**Hints.** `copy.deepcopy` makes a copy of everything, also of the dictionaries inside. Dates in the form `2026-07-31` can be compared as text, because the biggest unit comes first. `registry["issued"].get(id)` gives `None` for an unknown ID.

**What if** you looked only at the ID? The thief takes the ID of an honest graduate, writes his customer's name on another PDF, and signs. The ID is on the list, and everything is green. Only the fingerprint tells you that this is not the same paper.

**What if** you believed the date? *"Signed in March, and the laptop was stolen in June, so it is fine."* The thief writes the date himself.

**This is a piece of the project.** It is the rest of `verify`, and the first hour of your key plan.

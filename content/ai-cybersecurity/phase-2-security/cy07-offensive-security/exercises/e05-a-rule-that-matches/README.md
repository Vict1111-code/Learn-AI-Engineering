# E05. A rule that matches

**Scenario.** A detection rule, in a shared format like Sigma, is a small set of conditions over the fields of an event. If every condition holds, the rule fires and a human looks (lesson 4). You will write the tiny engine that decides whether one event matches one rule.

**Task.** Write `matches(event, rule)`.

- `event` is a dict of field names to values, e.g. `{"path": "/admin", "code": 403, "method": "GET"}`.
- `rule` is a dict of conditions. All must hold (AND):
  - `"field": value` — the event's field must **equal** `value`.
  - `"field": [a, b, ...]` — the event's field must be **one of** the list.
  - `"field|contains": text` — the event's field, as text, must **contain** `text` (case-insensitive).
- A field named in the rule but missing from the event never matches. Return `True` or `False`.

**Hints.** Loop over `rule.items()`. Detect the `|contains` suffix on the key and strip it to get the real field name. For the list case, test membership. Everything else is equality. Any single failed condition means `False`.

**What if** your engine handled equality but ignored `|contains`? It would silently pass events it should catch, because a rule that looks for a substring would behave as if it were always satisfied. A rule you cannot trust is worse than no rule.

**This is a piece of the project.** Each finding in your report gets a rule, and this is the matcher those rules run on.

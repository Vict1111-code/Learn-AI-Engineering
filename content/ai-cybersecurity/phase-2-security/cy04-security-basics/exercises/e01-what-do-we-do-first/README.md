# E01. What do we do first?

**Scenario.** Before the clinic uses the notes site, everybody has written down what they are afraid of. Mrs. Bello now has a pile of paper. You turn it into a list with an order that she can defend in front of the owner.

**Task.** Write `rank(risks)`. Each risk is a dictionary:

```text
{"name": "Laptop is stolen", "likelihood": 3, "impact": 4, "why": "two break-ins in this street"}
```

Return a **new** list of dictionaries with `name`, `score` and `band`:

- `score` is likelihood times impact.
- `band` is `"now"` for a score of 15 or more, `"plan"` for 8 to 14, and `"watch"` below 8.
- **One exception:** a risk with impact 5 is never only `"watch"`. It is at least `"plan"`. Something that can end the clinic is never "nothing to do".

The order: the highest score first. If two are equal, the higher impact first. If they are still equal, by name.

Raise a `ValueError` with the name of the risk in the message if:

- likelihood or impact is not a whole number from 1 to 5, or
- `why` is missing or contains only spaces. *A number without a reason is not accepted.*

**Hints.** Sort with a tuple as key. For "highest first" with numbers, use the minus sign: `key=lambda r: (-r["score"], ...)`. `True` counts as an `int` for `isinstance`, so use `type(x) is int`. Do not change the list that you were given.

**What if** you left out the exception? "Fire: 1 × 5 = 5, watch". The list would tell a clinic without a fire extinguisher that everything is fine.

**This is a piece of the project.** Your threat list there is ranked with exactly these rules.

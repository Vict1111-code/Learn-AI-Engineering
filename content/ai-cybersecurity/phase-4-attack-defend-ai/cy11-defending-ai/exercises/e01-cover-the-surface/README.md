# E01. Cover the surface

**Scenario.** Defence in depth means a control at every region of the attack surface (lesson 1). You run the coverage check from the defender's side: which regions have a control, and which are still open.

**Task.** Write `coverage(surface, controls)`.

- `surface` is a list of region names, in priority order.
- `controls` is a dict whose keys are the regions you have a control for.
- Return a dict `{"covered": [...], "open": [...]}`: the regions that are keys of `controls` and the regions that are not, each list in `surface` order.

**Hints.** Two comprehensions over `surface`: `r in controls` for covered, `r not in controls` for open.

**What if** you reported only the covered list? An open region is where the attacker starts, so the open list is the one that drives the next fix.

**This is a piece of the project.** Your hardening report opens with this coverage.

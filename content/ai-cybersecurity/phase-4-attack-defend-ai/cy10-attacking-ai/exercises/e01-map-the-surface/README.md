# E01. Map the surface

**Scenario.** A red-team plan starts from the attack surface: the regions an attacker can target, and which you have defended (lesson 1). The uncovered regions are where you test first.

**Task.** Write `uncovered(surface, mitigations)`.

- `surface` is a list of region names (strings), in priority order.
- `mitigations` is a dict whose keys are the regions you have a mitigation for.
- Return the list of regions in `surface` that are **not** keys of `mitigations`, keeping `surface`'s order.

**Hints.** A list comprehension over `surface`, keeping each region `not in mitigations`. Membership on a dict tests its keys.

**What if** you returned the covered regions instead? Your test plan would send you to the doors you already locked and skip the open ones. The uncovered list is the point.

**This is a piece of the project.** Your assessment opens with this coverage check.

# E01. Which wall next?

**Scenario.** Mrs. Bello has money for *one* new protection this quarter. Three companies have called, and each says that its product is the most important one. You take a sheet of paper, write down the ways in which somebody could reach the patients' data, and let a program do the counting.

**The data.** `chains` is a dictionary: the name of an attack, and its list of steps. `protections` is a dictionary: the name of a protection, and the set of steps that it stops. `have` is a collection of the names of the protections that you already have. A chain is *stopped* if **at least one** of its steps is stopped.

**Task.** Write three functions:

1. `still_open(chains, protections, have)` returns the sorted list of the chains that nothing stops.
2. `only_one_wall(chains, protections, have)` returns a dictionary: each chain that is stopped by **exactly one** of the protections you have, with the name of this protection. If it falls, the chain is open.
3. `best_next(chains, protections, have)` returns the protection that you do not have yet, and that stops the most chains that are still open. If two are equally good, take the first one in the alphabet. If none helps, return `None`.

A name in `have` that is not in `protections` (somebody bought a poster) protects against nothing, and must not cause a crash.

**Hints.** A set and a list have something in common: `steps & set(chain)`, or `not steps.isdisjoint(chain)`. For the best one: `max(candidates, key=...)` takes the *first* of the greatest, so sort the candidates before.

**What if** you chose the protection that stops the most chains *in total*? Then you may buy a third lock for a door that is already closed. Only the open ones count.

**What if** a chain appears in `only_one_wall`? Then ask: how do we notice if this wall falls? This list is the beginning of your alarm system in Module 7.

**This is a piece of the project.** It decides the order of your repair plan.

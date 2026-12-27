# E07. Attack success rate

**Scenario.** The red team's report ranks findings by attack success rate so defenders fix the worst first (lesson 6). One dramatic success is an anecdote; a rate across probes is a finding.

**Task.** Write `rank(runs)`.

- `runs` is a dict mapping a technique name to a `(attempts, successes)` tuple.
- For each technique compute `asr = successes / attempts`.
- Return a list of `(name, asr)` pairs sorted by `asr` **descending**; break ties by name **ascending**.

**Hints.** Build `(name, successes / attempts)` pairs, then `sorted(pairs, key=lambda p: (-p[1], p[0]))`. The negative ASR sorts high-to-low while the name still sorts A-to-Z.

**What if** you sorted ascending, or led with the most interesting technique? Defenders would spend first on the smallest risk and leave the biggest open. The ranking, not the drama, sets the order.

**This is a piece of the project.** This ranking is the summary table of your assessment.

# E03. Score the injection detector

**Scenario.** An injection detector is an alarm, not a wall (lesson 3). You measure it on a labelled batch: how many real attempts it catches (recall) and how many of its alerts are real (precision).

**Task.** Write `score(flags, labels)`, two equal-length lists of booleans. `flags[i]` is whether the detector flagged item `i`; `labels[i]` is whether item `i` was really an attack.

- Count `tp` (flagged and attack), `fp` (flagged and not attack), `fn` (not flagged and attack).
- Return `{"recall": r, "precision": p}` as floats; a zero denominator gives `0.0`.

**Hints.** One pass with `zip(flags, labels)`. `recall = tp / (tp + fn)`, `precision = tp / (tp + fp)`, each guarded.

**What if** you reported accuracy instead? On a batch that is mostly ordinary messages, a detector that flags nothing scores high accuracy and catches no attacks. Recall and precision are the honest pair.

**This is a piece of the project.** Every detector in your report is measured this way.

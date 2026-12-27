# E05. The base-rate trap

**Scenario.** A detector sounds superb, 99% recall, 1% false alarms, and still drowns an analyst in noise, because attacks are rare (lesson 3). You compute what really happens, from the rates alone.

**Task.** Write `expected(n, prevalence, recall, fpr)`.

- `n` is the number of events. `prevalence` is the fraction that are real attacks. `recall` is the fraction of attacks caught. `fpr` is the fraction of normal events wrongly flagged.
- Positives in the population: `n * prevalence`. Negatives: the rest.
- Return a dict `{"tp": tp, "fp": fp, "precision": p}` where `tp = positives * recall`, `fp = negatives * fpr`, and `p = tp / (tp + fp)` (or `0.0` if no alerts). `tp` and `fp` are floats; do not round.

**Hints.** Compute positives and negatives first, then `tp` and `fp`, then precision. No sampling, no randomness: this is arithmetic on the rates.

**What if** you assumed the classes were balanced (half attacks)? Precision would look fine, and you would be blindsided when, at the real 1-in-1000 rate, nine in ten alerts turn out to be noise. The prevalence is the term you cannot drop.

**This is a piece of the project.** You state your detector's precision at the real base rate, not at a convenient one.

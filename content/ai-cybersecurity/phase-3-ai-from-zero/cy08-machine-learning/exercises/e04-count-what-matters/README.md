# E04. Count what matters

**Scenario.** A model is judged by its mistakes, sorted into the four boxes of lesson 3. You turn those counts into precision and recall, the two numbers that tell the truth about a rare-event detector.

**Task.** Write `metrics(y_true, y_pred)`, lists of `0`/`1` labels of equal length, with `1` the positive ("attack") class.

- Count `tp` (true 1, pred 1), `fp` (true 0, pred 1), `fn` (true 1, pred 0).
- Return a dict `{"precision": p, "recall": r, "f1": f}` as floats.
- `precision = tp / (tp + fp)`, `recall = tp / (tp + fn)`, `f1 = 2*p*r/(p+r)`.
- If a denominator is zero, that value is `0.0`.

**Hints.** One pass with `zip(y_true, y_pred)` and three counters. Guard each division. F1 is the harmonic mean, and it is `0.0` when precision and recall are both `0.0`.

**What if** you swapped false positives and false negatives? Precision and recall would trade places, and you would think a noisy model was a careful one. Which mistake is which is the whole point of the four boxes.

**This is a piece of the project.** You report your model with these, never with accuracy alone.

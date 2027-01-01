# E05. Recompute the metrics from the counts

**Scenario.** A paper (invented for this exercise) on detecting fake news in Nigerian Pidgin gives, in its appendix, the raw counts of its classifier on the test set (true and false positives, false negatives, true negatives) and, in the main table, accuracy, precision, recall and F1 in percent. Question 5 of lesson 2 says: *do the numbers agree with each other?* A reviewer recomputes the table from the counts. Sometimes a number was copied from another run, and sometimes "F1" means a different average than you think. You write the checker.

Only the Python standard library is needed.

**Task.**

- `metrics(tp, fp, fn, tn)`: a dictionary with `accuracy`, `precision`, `recall` and `f1`, as fractions. A metric whose denominator is 0 is `0.0`. Raise `ValueError` if all four counts are 0 or any is negative.
- `f1_from(precision, recall)`: the harmonic mean, or `0.0` if both are 0.
- `mismatches(reported, tp, fp, fn, tn, decimals=1)`: `reported` maps some of the four metric names to **percentages** as printed in the paper, rounded to `decimals` places. Recompute each one, and return the sorted list of the names whose printed value is not what rounding your value would give. Count a value as matching when it differs from `100 · yours` by at most half a unit in the last printed place, plus `1e-9`.
- `micro_and_macro_f1(per_class)`: `per_class` is a list of `(tp, fp, fn)` tuples, one per class. **Micro** F1 adds up the counts of all classes first and computes one F1. **Macro** F1 computes the F1 of each class and takes their mean. Returns `(micro, macro)`.

**Why this is a piece of the project.** "I recomputed F1 from the counts in appendix B and got the printed value" is exactly the kind of checked number the project asks for in two of your summaries.

**What if** the F1 in the table matches neither your micro nor your macro value? Maybe it is a weighted average, or the F1 of only the positive class, or from another run. Write down what you found and the most likely explanation. Do not accuse anyone: ask, or say it is unclear.

*Adapted from the 01 Edu subject [train-and-evalute-machine-learning-models, exercises 1, 2 and 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*

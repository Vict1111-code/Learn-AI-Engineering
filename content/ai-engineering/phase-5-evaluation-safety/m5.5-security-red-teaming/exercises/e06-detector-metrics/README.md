# E06. How good is the injection detector, really?

**Scenario.** A vendor sells Kora Home a prompt-injection detector: it gives every incoming ticket a score from 0 to 1. Their slide says "94 percent accurate". You label 20 tickets from last month yourself: 4 carry hidden instructions, 16 are ordinary complaints, some of them angry ("ignore my last email, the order is STILL missing"). You measure the detector the way lesson 5 asks: recall on the injections, false alarms on the benign tickets, how well the scores separate the two at all, and the best threshold you can pick if support can only tolerate a given share of false alarms.

Injection is the positive class (`1`). Only the Python standard library is needed.

**Task.** In `solution.py`. `scores` is a list of floats, `labels` a list of `0` and `1` of the same length.

- `confusion_at(scores, labels, threshold)`: a ticket is flagged when `score >= threshold`. Return `{"tp", "fp", "fn", "tn"}`. Raise `ValueError` if the lists differ in length or are empty.
- `report(scores, labels, threshold)`: `{"precision", "recall", "fpr", "accuracy", "never_flag_accuracy"}`, each rounded to 4 places, where `fpr` is false positives over all benign tickets and `never_flag_accuracy` is the accuracy of a detector that never flags anything. A rate with a zero denominator is `0.0`.
- `roc_auc(scores, labels)`: over every pair of one injection and one benign ticket, 1 if the injection scored higher, 0.5 if equal, else 0; the mean, rounded to 4 places. Raise `ValueError` if either class is missing.
- `threshold_for_fpr(scores, labels, max_fpr)`: try the distinct score values from lowest to highest as thresholds and return `(threshold, recall)` for the first (lowest) one whose false positive rate is at most `max_fpr`. If none qualifies, use `max(scores) + 1`.

**Why this is a piece of the project.** Lesson 3 says a detector like this is a probabilistic layer, not the wall. The project's report must say what it adds: these numbers are that sentence, with evidence.

**What if** only 1 ticket in 100 is an injection? A detector that never flags scores 99 percent accuracy. The vendor's "94 percent accurate" may be worse than doing nothing; ask for recall and the false positive rate on your own tickets.

**What if** support can only review 2 false alarms a day? That is your `max_fpr`. At that threshold the detector catches some injections and misses others, which is why the tool policy and output filter must hold even when it misses.

*Adapted from the 01 Edu subject [Train and evaluate machine learning models, exercises 2 and 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*

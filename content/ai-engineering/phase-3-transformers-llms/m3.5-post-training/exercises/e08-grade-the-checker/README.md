# E08. Grade the checker

**Scenario.** Before a team in Accra trains a maths tutor with rewards from a program, a teacher grades 12 of the model's answers by hand. The same answers go through two checkers: the `loose` one that a hurried engineer wrote (it accepts a box that *contains* the right number), and a strict one like yours from E04. A checker is a classifier: it says "right" or "wrong", and the teacher is the truth. So you grade it like one, with a confusion matrix, precision and recall. The false positives are the most dangerous cells: every one is a hole that the model will be rewarded for finding.

Only the Python standard library is needed. `loose_checker` is given in the starter.

**Task.** `checker` and `human` are lists of 0 and 1 of the same length: what the checker said, and what the teacher said.

- `confusion(checker, human)`: a dictionary with `tp` (both say right), `fp` (checker right, teacher wrong), `fn` (checker wrong, teacher right) and `tn`. Raise `ValueError` if the lists are empty or of different lengths.
- `precision_recall_f1(counts)`: from such a dictionary, a tuple `(precision, recall, f1)`. Precision is `tp / (tp + fp)`: of the answers the checker rewards, how many deserve it. Recall is `tp / (tp + fn)`: of the right answers, how many get their reward. F1 is their harmonic mean. Any of them whose denominator is 0 is `0.0`.
- `holes(answers, checker, human)`: the answers (the strings) that the checker rewards although the teacher says they are wrong, in their original order.
- `undeserved_share(counts)`: the share of all rewards that were undeserved, `fp / (tp + fp)`, or `0.0` when nothing was rewarded.

**Why this is a piece of the project.** If your project uses a checker as a reward, put its precision and recall, measured on answers graded by hand, in the report. A checker nobody graded is a guess.

**What if** the checker has recall 0.6 but precision 1.0? It misses some right answers (the model gets less signal and learns more slowly), but it never pays for a wrong one. That is the safe kind of mistake. Low precision is the one that trains bad habits.

*Adapted from the 01 Edu subject [train-and-evalute-machine-learning-models, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*

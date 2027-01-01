# E08. Does the winner really win?
**Scenario.** Every week someone in the team says "Adam beat SGD". Then somebody asks how many seeds, which learning rates, and whether SGD was tuned at all, and the meeting runs long. You write the four small functions that turn raw sweep results into a sentence that survives those questions.

**Task.** A **sweep** is a dict `{learning_rate: [score for each seed]}`. Validation losses are lower-is-better; accuracies are higher-is-better. A score that is `nan` or infinite means the run diverged.

- `mean_and_std(values)`: the mean and the **sample** standard deviation (divide by `n - 1`) as floats. For one value the std is `0.0`. Raise `ValueError` for an empty list.
- `pick_best(loss_sweep)`: the learning rate with the lowest mean validation loss, and that mean, as `(lr, mean)`. Leave out every learning rate with at least one diverged seed. Raise `ValueError` if nothing is left.
- `stable_range(acc_sweep, within=0.01)`: the sorted list of learning rates whose mean accuracy is at least `best_mean - within`. Leave out diverged learning rates. (Part C.1 of the project: a wide range is worth more than a tiny gain.)
- `verdict(a, b, name_a="A", name_b="B")`: `a` and `b` are test accuracies of two methods over new seeds. Let `diff = mean(a) - mean(b)` and `se = sqrt(std_a**2 / len(a) + std_b**2 / len(b))`. If `abs(diff) <= 2 * se`, return `"no clear winner"`. Otherwise return, for example, `"B wins by 0.007"`: the winner's name and `abs(diff)` with three decimals.

**Why this is a piece of the project.** Part B of the project asks for the same tuning budget for everyone, a choice by validation loss, and test results over 5 new seeds. This is the code that turns those numbers into the table and the last sentence of your report.

**What if** you chose the best learning rate by the *test* accuracy? You would have tuned on the test set, and the winner's number would be too good by about the noise between seeds. With differences of 0.002 to 0.005 between entries, that is enough to invent a winner.

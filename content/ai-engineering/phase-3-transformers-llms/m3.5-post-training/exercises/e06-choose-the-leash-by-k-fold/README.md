# E06. Choose the reward model's setting by k-fold

**Scenario.** A start-up in Nairobi has only 200 pairs of answers that its support agents compared, and every answer is described by ten features: helpfulness, length, and eight others that, as it happens, mean nothing. A reward model with so few pairs can learn the noise. The L2 penalty from E03 keeps the weights small, but how large should it be? You cannot test on the same pairs you trained on, and you cannot spare pairs for a big test set. So you use **k-fold cross-validation**: split the pairs into k parts, train k times on k − 1 parts, and test each time on the part that was left out.

Only NumPy is needed. `make_preferences` and `fit_reward_model` are given in the starter. They are E03's data and fit, with eight useless features added.

**Task.**

- `kfold_indices(n, k)`: a list of `k` pairs `(train, test)`, both lists of Python `int`s. No shuffling: the test parts are consecutive blocks, in order. When `n` is not divisible by `k`, the first `n % k` blocks get one extra item. So `n = 10, k = 5` gives the test blocks `[0, 1]`, `[2, 3]`, …, `[8, 9]`, and `n = 11, k = 3` gives blocks of 4, 4 and 3. `train` is every other index, in increasing order. Raise `ValueError` unless `2 <= k <= n`.
- `cross_val_accuracy(good, bad, l2, k=5)`: for each fold, fit a reward model on the training pairs with `fit_reward_model(good[train], bad[train], l2)`, and measure on the test pairs the share where the good answer gets the **strictly** higher reward. Returns the list of the `k` accuracies.
- `choose_l2(good, bad, grid, k=5)`: returns `(best, means)`. `means` is a dictionary from each value in `grid` to the mean of its cross-validated accuracies. `best` is the value with the highest mean. If several share the highest mean (count two means as equal when they differ by less than `1e-9`, because sums of floats are not exact), take the **largest** of them: with equal evidence, prefer the simpler model.

**Why this is a piece of the project.** In the project you decide how far a training change may go (a learning rate, a number of steps, `beta`). Choosing it on data you held out is what makes the number in your report believable.

**What if** the folds disagree more than the settings do? With 200 pairs, one fold can score 0.75 and another 0.875 with the same setting, while the four settings differ by less than 0.01 on average. Then the choice hardly matters, and the honest report says so. Cross-validation tells you that, too.

**What if** you pick the setting on the test set, and then report the test accuracy? The number is too good: you used the test set to choose, so it is no longer a test. With 200 pairs, the gap can be several points. Keep one final test set that you look at only once.

*Adapted from the 01 Edu subject [model-selection-methodology, exercises 1 and 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/model-selection-methodology), rewritten for this course.*

# E03. A reward model, and how it is fooled
**Scenario.** People compared 3,000 pairs of answers from your assistant. You want a model that gives every new answer a score, so that you can train against it. Before that, you want to know two things: how often it agrees with people, and what else it has learned besides quality.

Only NumPy is needed.

**The data.** `make_preferences` in the starter invents the comparisons, so that the truth is known. Each answer has two features: its real **helpfulness**, and its **length**. The people who judged mostly followed helpfulness, but they also liked long answers a little. That is a known habit of real raters.

**Task.**

- `preference_probability(r_a, r_b)`: the Bradley-Terry model: the chance that `a` is preferred, `sigmoid(r_a − r_b)`. It must work for large differences.
- `fit_reward_model(good, bad, steps=2000, lr=0.5, l2=1e-3)`: `good` and `bad` are `(pairs, features)`. A linear reward `r = features @ w`. Minimize the mean of `−log sigmoid(r_good − r_bad)` plus `l2 · |w|²`, with plain gradient descent from `w = 0`. Returns `w`.
- `accuracy(w, good, bad)`: the share of pairs in which the good answer gets the higher reward.
- `agreement(a, b)`: two lists of the same pairs labelled by two different people, as 1 if the first answer won and 0 otherwise. The share where they agree. No reward model can agree with people more often than people agree with each other.
- `best_of_n(rewards)`: `rewards` is `(prompts, n)`. Returns the index of the highest reward in each row. This is the simplest way to use a reward model: write n answers, keep the best one.

**What if** you pick the best of 64 answers by your reward model? You get answers that the model likes most. If it has learned that long is good, these will be very long, longer than helpfulness alone would ever choose. This is called **reward hacking**, and the tests make you measure it.

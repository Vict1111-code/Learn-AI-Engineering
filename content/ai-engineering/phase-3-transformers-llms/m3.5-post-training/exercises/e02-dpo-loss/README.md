# E02. The DPO loss
**Scenario.** You have pairs of answers, and for each pair a person said which one is better. Direct preference optimization (DPO) turns these pairs into training without a separate reward model and without reinforcement learning: it is one loss that you can add to your training loop. You write it, check its gradient, and watch what `beta` does.

Only NumPy is needed.

**The idea in one line.** For each pair, compare how much more likely the model makes the good answer than the reference model does, with the same for the bad answer:

`h = beta · ((log π(good) − log π_ref(good)) − (log π(bad) − log π_ref(bad)))`, and the loss is `−log sigmoid(h)`.

**Task.**

- `sequence_logprob(logits, tokens, mask)`: `logits` is `(batch, t, vocab)` and already lined up with `tokens` `(batch, t)`, so `logits[:, j]` scores `tokens[:, j]`. `mask` is `(batch, t)` with 1 for tokens of the answer. Returns `(batch,)`: the sum of the log-probabilities of the answer tokens. It must work for large scores.
- `log_sigmoid(x)`: without a warning, also for `x = ±1000`.
- `dpo_loss(policy_good, policy_bad, ref_good, ref_bad, beta)`: all are arrays of sequence log-probabilities. Returns `(loss, good_rewards, bad_rewards)`: the **mean** loss, and the implicit rewards `beta · (log π − log π_ref)` of each answer.
- `dpo_gradient(policy_good, policy_bad, ref_good, ref_bad, beta)`: returns `(d_good, d_bad)`, the derivatives of the mean loss with respect to `policy_good` and `policy_bad`.
- `train_table(pairs, answers, beta, steps=500, lr=1.0)`: a tiny "model" that has, for each prompt, a table of scores over `answers` possible answers, all starting at 0. Its policy is the softmax of the table, and the reference is the starting table. `pairs` is a list of `(prompt, good, bad)`. Train with plain gradient descent on the mean DPO loss over all pairs, using your `dpo_gradient` and the fact that the derivative of `log softmax(s)[a]` with respect to `s` is `onehot(a) − softmax(s)`. Returns the final table, shape `(prompts, answers)`.

**What if** `beta` is very small? Then the loss stays high until the margin is large, so the model must move far from the reference before it is satisfied. A large `beta` is satisfied with a small change. `beta` is the leash that keeps the model close to where it started.

# E07. Steps, tokens and the schedule
**Scenario.** The plan says "train on 20 billion tokens". The training script does not know tokens: it knows batch size, context length, gradient accumulation, the number of GPUs and steps. A wrong conversion means the run ends at a tenth of the plan, or runs ten times too long and burns the budget. You write the converter and the learning-rate schedule that goes with it.

Only the Python standard library is needed.

**Task.**

- `tokens_per_step(batch, context, accumulation=1, gpus=1)`: the tokens in one optimizer step. Each GPU processes `accumulation` micro-batches of `batch` windows of `context` tokens before the step.
- `steps_for(tokens, batch, context, accumulation=1, gpus=1)`: the number of steps needed to see at least `tokens` tokens (round **up**).
- `learning_rate(step, steps, top, warmup, low=0.1)`: steps count from 0. While `step < warmup`: `top * (step + 1) / warmup`. Then half a cosine wave from `top` at `step = warmup` down to `low * top` at `step = steps`, and `low * top` after that. Raise `ValueError` if `warmup >= steps`.
- `schedule_table(steps, top, warmup, points=5, low=0.1)`: `points` pairs `(step, rate)`, at the steps `round(i * (steps - 1) / (points - 1))` for `i = 0 ... points - 1`. Raise `ValueError` if `points < 2`.
- `epochs(tokens, dataset_tokens)`: how many times the run reads the whole data set, as a float.

**Why this is a piece of the project.** Your plan for a billion parameters must give the batch, the number of steps, the warm-up and the schedule, and they must add up to the tokens that you promise. These functions are that check.

**What if** `epochs` comes out at 4 or more? Then the model reads every document four times. A few repeats are fine; many repeats, like copies, start to teach the data by heart. Either find more text or choose a smaller model: lesson 3 explains the trade.

**What if** the warm-up is 2,000 steps, but the whole run has only 1,500? The rate never reaches its top, and the cosine never starts. The check in `learning_rate` is there to catch a plan like that.

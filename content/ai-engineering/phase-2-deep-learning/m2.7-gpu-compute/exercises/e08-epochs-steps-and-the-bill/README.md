# E08. Epochs, steps and the bill

**Scenario.** A logistics company in Mombasa wants a quote before it rents a GPU: "We have 1.2 million delivery records, we want 5 epochs, how long and how much?" The answer depends on three words that people mix up all the time: an **epoch** (one pass over all the data), a **batch** (the rows in one forward pass) and a **step** (one update of the weights, which with accumulation covers several batches). You write the arithmetic, and the one measurement that says whether a faster GPU would even help.

**Task.** Standard library only.

- `batches_per_epoch(n, batch, drop_last=False)`: how many forward passes one epoch needs. With `drop_last`, an incomplete last batch is skipped; otherwise it counts.
- `optimizer_steps(n, batch, epochs, accumulate=1, drop_last=False)`: weight updates in the whole run. Each epoch has `batches_per_epoch` batches, and every `accumulate` batches make one step; an incomplete group at the end of an epoch still makes one step.
- `plan_cost(n, batch, epochs, seconds_per_batch, price_per_hour, drop_last=False)`: return `(hours, price)` for the whole run, both floats, where the time is `batches × seconds_per_batch`. Accumulation does not change the time: the same batches go through the GPU.
- `bottleneck(stages)`: `stages` is a dict from a stage of one training step (`"load"`, `"forward"`, …) to its measured seconds. Return `(name, share)` of the slowest stage, where `share` is its part of the total. For equal times, the first in the dict.

**Check yourself on paper first.** 1,000 rows, batch 64: 16 batches (the last one has 40 rows), or 15 with `drop_last`. With `accumulate=4`, 4 steps per epoch.

**What if** you quoted the price by *steps* and used accumulation of 8? You would quote an eighth of the real time. Every batch still passes through the GPU. Accumulation saves memory, never time.

**What if** `bottleneck` says the loader takes 60 % of a step? Then the GPU is idle 60 % of the time, and a GPU twice as fast saves only 20 % (the `speedup` of E04). Spend the money on data loading first.

**Why this is a piece of the project.** The last question of your calculator is "for how long, and for how much money?". These functions answer it, and `bottleneck` is the check that decides whether the answer should be "a bigger GPU" at all.

*Adapted from the 01 Edu subject [Keras, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/keras), rewritten for this course.*

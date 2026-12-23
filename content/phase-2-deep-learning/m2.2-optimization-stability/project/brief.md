# Project: Which Optimizer Wins?

## The real problem
Your team trains many small networks, and everybody has a favourite optimizer. Somebody read that a new one is "always better". The team lead wants one default setting for everyone, on **one page, backed by a fair experiment**. A fair experiment is the hard part: most optimizer comparisons on the internet are unfair to the loser.

## What you build
A folder `m2.2-optimizer-report/` in **your solutions repo**.

### Data and model
- Download `data.py` below. It loads real handwritten digits with a fixed split: 1,000 for training, 300 for validation and 497 for the test.
- The network is `[64, 64, 64, 10]` with ReLU, written in **NumPy** with your own backward pass from Module 2.1 and stable losses. Train for 400 steps with batches of 64.
- Baseline first: scikit-learn's logistic regression reaches a test accuracy of about 0.972 here. Keep that number in view.

### Part A: the tools
1. `optim.py`: your SGD, momentum, Adam and AdamW from E01, plus `lr_at` and `clip_by_norm` from E02.
2. `net.py`: forward, backward, starting weights, and a gradient check that runs in the tests.
3. `train.py`: one function that takes a configuration and returns the whole history: loss, learning rate and gradient norm per step. Every run is logged with your Module 1.6 tracker.

### Part B: a fair comparison
1. Four optimizers, each with a constant rate and with warmup plus cosine: **eight entries**.
2. Give every entry the **same tuning budget**: at least 6 learning rates that are multiples of about 3, and 3 seeds each. Decide by the mean *validation loss*.
3. If the best rate is at the edge of your range, extend the range.
4. Run the best setting of each entry with 5 **new** seeds and report the mean and the standard deviation on the test set. Use the test set only here.
5. Show how the answer changes for somebody who compares all four optimizers at one shared learning rate.

### Part C: sensitivity and stability
1. For each optimizer, how wide is the range of learning rates that stays within 1 percentage point of its best validation accuracy? A wide range is worth more to a team than a tiny gain.
2. Feed one bad batch at step 200 (pixels 16 times too large, shuffled labels). Compare with and without clipping, and plot the gradient norm.
3. Start with weights 10 times too large. Compare the first loss with `log(10)`. Which of warmup, clipping or a normalization layer helps most?

### The report
`report.md`, **one page**, with at most three charts:
- the recommended default and the reason
- the table with eight rows: best learning rate, validation loss, test accuracy with its spread
- one chart with the loss curves of a full learning-rate sweep for one optimizer
- an honest answer to "does the winner really win?" Compare the differences with the spread between seeds, and with the baseline
- what you did not test

### Tests
At least 10 meaningful pytest tests, including: the gradient check; two optimizers against numbers you worked out by hand; the schedule at its corners; clipping keeps the direction; the same seed gives the same history; no test rows are used in tuning; and a run that explodes is recorded as such instead of crashing the sweep.

## The numbers to compare with
In my own run, the best setting of each entry reached a mean test accuracy between 0.972 and 0.980 over 5 seeds, with standard deviations between 0.002 and 0.005. Your best entry should reach **at least 0.97**. "They are nearly the same" is a possible and respectable conclusion. Claiming a winner that the numbers do not show is not.

## Out of scope
PyTorch (that is the next module), GPUs, larger data, and new optimizers.

## Hints
- The whole experiment is a few hundred short runs. Mine took about half a minute, so test on 20 steps first and then let it run.
- Draw learning rates on a logarithmic axis.
- Plot smoothed training loss *and* the raw line. The raw line shows instability.
- Write the sentence you want to defend before you make the charts, then check whether it is true.

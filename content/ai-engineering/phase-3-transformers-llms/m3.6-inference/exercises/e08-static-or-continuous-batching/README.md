# E08. Static or continuous batching

**Scenario.** A translation service for a ministry in Abuja gets requests of very different lengths: some replies are 5 tokens, some 400. The first server filled a batch of 8 requests, ran it until the **longest** reply was finished, and only then took the next 8. Short replies waited for long ones, and their slots sat empty. Modern engines use **continuous batching**: as soon as one reply is done, its slot takes the next waiting request. You simulate both, step by step, and compare.

Only the Python standard library is needed.

**The model of time.** All requests arrive at the start, in the order of the list. Time goes in decode steps 1, 2, 3, …. A running request makes one token per step, and a request of length `L` needs `L` steps. A request that starts at step `s` finishes at step `s + L − 1`. Ignore the prefill.

**Task.** `lengths` is a list of output lengths, each at least 1 (otherwise `ValueError`), and `slots` is the batch size (at least 1, otherwise `ValueError`).

- `static_batching(lengths, slots)`: cut the list into batches of `slots` requests, in order. The first batch starts at step 1. Each request finishes at its batch's start plus its own length minus 1. The next batch starts only after the longest request of the batch before has finished. Returns the list of finish steps, in the order of `lengths`.
- `continuous_batching(lengths, slots)`: at the start of every step, every free slot takes the next waiting request. Returns the finish steps, in the order of `lengths`.
- `summary(lengths, finish, slots)`: a dictionary with `steps` (the last finish step), `mean_finish` (the mean of the finish steps), `throughput` (all tokens divided by `steps`), and `busy` (the share of all slot-steps, `slots · steps`, in which a slot made a token).

**Why this is a piece of the project.** In the project you measure your GPT with several requests at once. This simulation tells you what a better scheduler could win before you write one.

**What if** all replies have the same length? Then both ways give exactly the same times: continuous batching only wins when lengths differ. Real traffic has very different lengths, which is why every serious serving engine schedules this way.

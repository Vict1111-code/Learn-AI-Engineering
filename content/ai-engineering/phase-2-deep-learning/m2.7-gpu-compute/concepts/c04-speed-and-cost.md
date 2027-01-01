---
id: c04
title: "Speed and cost: find the bottleneck before you pay"
minutes: 60
---

## In plain words

At a busy restaurant, buying a faster stove is useless if the cook waits most of the evening for the vegetables to arrive. First you watch one service with a clock: how long for the delivery, the cutting, the cooking, the plating. Then you fix the slowest part. A training step has stages too: loading the data, moving it to the GPU, the forward and backward pass, the update. Measure each one before you spend money. Remember: only the slowest stage is worth speeding up, and the GPU is not always the slowest.

## Concept

GPU time costs money, and a surprising part of it is spent waiting: for data, for a `print`, for one slow operation. The rule for making things faster is old and still ignored: **measure first**. A training step has a few stages, one of them is the slowest, and only that one is worth your work. This lesson shows you how to measure correctly, which is harder on a GPU than you think, and how to decide whether a faster machine would help at all.

## Deep dive

**The clock lies on a GPU.** The CPU sends work to the GPU and continues at once. If you stop the clock right after `model(x)`, you have measured how long it takes to *order* the work. Call `torch.cuda.synchronize()` before each reading. The first steps are slow for other reasons, so ignore the first few, and take the median of several.

**Is the GPU busy?** Run `nvidia-smi` during training. A use of 95% means that the GPU is working (not necessarily well). A use of 30% means that it waits, almost always for data.

**The one-minute test.** Time the loader alone, without a model. Then time the model alone, on one batch that you use again and again. The larger number is your bottleneck.

**If the data is slow:** more `num_workers`, `pin_memory=True` together with `.to(device, non_blocking=True)`, files prepared once instead of in every epoch, simpler augmentation, or augmentation on the GPU.

**If the model is slow:** a larger batch, mixed precision, `torch.compile(model)`, and a look at the profiler. `torch.compile` translates your model into faster code. The first steps take much longer, so it is worth it only for longer runs.

**Hidden waiting.** `loss.item()`, `print(tensor)`, `tensor.cpu()` and `if tensor > 0` force the CPU to wait for the GPU. Once per hundred steps is fine. In every layer it is a disaster.

**The profiler.** `torch.profiler.profile()` shows the time and memory of each operation. Sort by total time and look at the top five. Do not read further.

**Amdahl's law.** If a stage takes the share `s` of the time and you make it `f` times faster, the whole becomes `1 / ((1 - s) + s / f)` times faster. Use it *before* you optimize or buy. A stage that takes 20% of the time can never give you more than a factor of 1.25.

**Compare by price, not by speed.** The useful number is *examples per unit of money*. A GPU that is three times as fast and costs four times as much per hour is the worse choice, unless your own waiting time is expensive, and often it is. Prices change all the time, so look them up on the day.

**Cheap machines that can vanish.** Many providers sell machines at a discount that they may take back at any moment. With the checkpoints from Module 2.3, this is an excellent deal. Without them, it is a lottery.

**Before you start a long run:** 100 steps for the speed, the budget from lesson 1 for the memory, the five checks from Module 2.6 for the code. Then calculate the end time and the price, and write both into the log. If the run then takes twice as long as calculated, something is wrong, and you know it after an hour.

## Technical example

A pretend training step with a slow loader. We measure each stage, find the bottleneck, and predict what three possible investments would bring. Then we make the best repair and check the prediction. The loader and the model only wait, so that the example behaves the same on every computer.

```python
# Run this in a real terminal on your own computer: it needs threads, which the browser does not have.
import time
from concurrent.futures import ThreadPoolExecutor
from statistics import median

LOAD, TRAIN = 0.030, 0.010                       # seconds per batch

def load_batch(i):
    time.sleep(LOAD)
    return i

def train_step(batch):
    time.sleep(TRAIN)

def timed(f, *args, repeats=10):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        f(*args)
        times.append(time.perf_counter() - start)
    return median(times)

load, train = timed(load_batch, 0), timed(train_step, 0)
share = load / (load + train)
print(f"the loader takes {share:.0%} of a step")

def speedup(share, factor):
    return 1 / ((1 - share) + share / factor)

print(f"GPU twice as fast:          {speedup(1 - share, 2):.2f} times faster in total")
print(f"GPU infinitely fast:        {speedup(1 - share, 1e9):.2f} times")
print(f"loader four times as fast:  {speedup(share, 4):.2f} times")

def epoch(workers, batches=60):
    start = time.perf_counter()
    if workers == 0:
        for i in range(batches):
            train_step(load_batch(i))
    else:
        with ThreadPoolExecutor(workers) as pool:                # prepares batches while the model works
            for batch in pool.map(load_batch, range(batches)):
                train_step(batch)
    return time.perf_counter() - start

slow = epoch(0)
for workers in (1, 2, 4, 8):
    print(f"{workers} workers: {slow / epoch(workers):.1f} times faster")
```

Running it prints something close to this:

```
the loader takes 75% of a step
GPU twice as fast:          1.14 times faster in total
GPU infinitely fast:        1.34 times
loader four times as fast:  2.28 times
1 workers: 1.3 times faster
2 workers: 2.6 times faster
4 workers: 3.8 times faster
8 workers: 3.8 times faster
```

Even an infinitely fast GPU would make this training only a third faster. Four workers, which cost nothing, make it almost four times faster. Eight bring nothing more, because now the *model* is the bottleneck. The bottleneck always moves. After each repair, measure again, and stop when the gain is no longer worth your time.

(Four workers do better than the formula says, because loading now happens *at the same time* as training, instead of before it.)

## Real-life scenario

A company trains every night on a rented GPU for 4 hours. The manager approves a model that is twice as fast and costs twice as much. The training now takes 3 hours and 40 minutes, and the bill has almost doubled. What if somebody had run the one-minute test? The loader alone took 82% of the step: it opened large images from a network drive. They go back to the old GPU, copy the images to the local disk, and store them in a smaller size. The training takes 50 minutes. The money they save in a month is more than the new GPU had cost.

## Common mistakes

- Stopping the clock without `synchronize()`.
- Counting the first steps.
- Optimizing the stage you find interesting instead of the slowest one.
- `loss.item()` in every step of a fast loop.
- Renting a faster GPU to wait for the same slow disk.

## Check yourself

1. You measure 0.4 ms for a forward pass of a large model on a GPU. What went wrong?
2. The backward pass takes 50% of a step and you make it three times faster. How much faster is the step?
3. What if GPU A costs 1 per hour and trains 200 examples per second, and GPU B costs 3 and trains 500? Which one is cheaper per example? When would you still take the other?
4. After a repair, the GPU is busy 95% of the time. Name two next steps.

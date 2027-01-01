# Worked examples: GPU and compute practice

All measured numbers come from a CPU with two cores. The memory for the backward pass is the same on a GPU, the times are not.

## Example 1. The file is not the bill

```python
def boxes(params, states):
    return [params * 4 / 1e9, params * 4 / 1e9, params * 4 * states / 1e9]

for name, params in (("small CNN", 77_754), ("124 million", 124e6), ("3 billion", 3e9)):
    w, g, o = boxes(params, 2)
    print(f"{name:<12} file {w:7.3f} GB   training with Adam {w + g + o:7.3f} GB, before the first example")
```

It prints:

```text
small CNN    file   0.000 GB   training with Adam   0.001 GB, before the first example
124 million  file   0.496 GB   training with Adam   1.984 GB, before the first example
3 billion    file  12.000 GB   training with Adam  48.000 GB, before the first example
```

**Scenario.** "The model is 12 GB, and the GPU has 24." *Does it fit?* For prediction yes. For training with Adam it is twice too large, with any batch.

## Example 2. Paper against measurement

For a small CNN with batches of 32: 51.90 MB on paper, 51.91 MB measured.

**Scenario.** Your estimate and the GPU disagree by a factor of two. *Who is right?* Measure what PyTorch stores, on the CPU. If this agrees with your paper, look for temporary space, fragmentation, or an old graph that is still alive.

## Example 3. Five ways to run the same step

| | Kept after the forward pass | Time on my CPU |
|---|---|---|
| Whole batch | 17.38 MB | 93 ms |
| 4 pieces | 4.40 MB | 132 ms |
| Checkpoint, every block | 8.99 MB | 131 ms |
| Checkpoint, every 4 blocks | 2.70 MB | 113 ms |
| Both | 0.73 MB | 130 ms |

**Scenario.** *Why is a checkpoint at every block worse than at every fourth?* It keeps 16 segment inputs instead of 4. But remember the other side: with longer segments, more must exist at the same time in the backward pass. The best length lies in between, near the square root.

## Example 4. The saving that costs more

Eight wide layers with a batch of 64: 2.4 MB in 32 bits and 15.9 MB with autocast. Three convolutions with a batch of 16: 51.1 MB and 25.7 MB.

**Scenario.** *What if you switch on mixed precision and run out of memory?* Compare the size of the 16-bit weight copies with half of your activations. For a wide model with small batches, the copies win.

## Example 5. The update that disappeared

`1 + 0.001` is 1.0 in `bfloat16`.

**Scenario.** A model converted with `.half()` or `.bfloat16()` stops improving early. *What do you compare?* The weights before and after 100 steps, bit by bit. Keep the weights in `float32` and use autocast.

## Example 6. The GPU that would not have helped

The loader took 75% of a step. An infinitely fast GPU gives a factor of 1.34. Four workers gave 3.8.

**Scenario.** Your manager offers to pay for a better GPU. *What do you show her?* These three numbers, for your own training. They take ten minutes to measure.

## Example 7. Small gradients in 16 bits, and the rescue

NumPy has the same `float16` as a GPU. Five gradients of very different sizes go into 16 bits, once as they are and once multiplied by 1024 (loss scaling), and come back to 32 bits.

```python
import numpy as np

grads = np.array([3e-9, 4e-8, 2e-7, 5e-5, 1e-2], dtype=np.float32)    # gradients of five layers
for scale in (1, 1024):
    half = (grads * scale).astype(np.float16)
    back = half.astype(np.float32) / scale                             # unscale in 32 bits
    print(f"scale {scale:>4}: lost {int((half == 0).sum())} of 5, back in float32:", " ".join(f"{v:.1e}" for v in back))
with np.errstate(over="ignore"):
    print("scale 2**23: the largest one becomes", (grads[-1:] * 2**23).astype(np.float16)[0])
```

It prints:

```text
scale    1: lost 1 of 5, back in float32: 0.0e+00 6.0e-08 1.8e-07 5.0e-05 1.0e-02
scale 1024: lost 0 of 5, back in float32: 3.0e-09 4.0e-08 2.0e-07 5.0e-05 1.0e-02
scale 2**23: the largest one becomes inf
```

Without scaling, the smallest gradient is lost completely and the next two come back wrong (6.0e-08 instead of 4.0e-08, 1.8e-07 instead of 2.0e-07), because numbers that small have only a few bits left in `float16`. With a scale of 1024, all five survive. But the scale cannot grow without limit: at 2²³ the largest gradient is above 65,504 and becomes `inf`. A dynamic scaler halves the scale when that happens and skips the step.

**Scenario.** The first layers of a speech model stop learning after you switch to `float16`. *What if* you print the share of gradients that are exactly 0, in 32 and in 16 bits? If it jumps, it is underflow, and the scaler (or `bfloat16`) is the repair. Exercise 5 writes this check.

## Example 8. Which box is too large?

Lesson 1 says to find the box before you pick a remedy. The same model with three batch sizes:

```python
def boxes(params, values_per_example, batch):
    gb = 1e9
    return {"weights": params * 4 / gb, "gradients": params * 4 / gb, "adam": params * 8 / gb,
            "activations": values_per_example * batch * 4 / gb}

params, per_example = 350e6, 60e6                    # a 350-million-parameter model, 60 million kept values per example
for batch in (1, 8, 32):
    b = boxes(params, per_example, batch)
    total = sum(b.values())
    biggest = max(b, key=b.get)
    print(f"batch {batch:>2}: total {total:5.1f} GB, largest box {biggest} ({b[biggest] / total:.0%})")
```

It prints:

```text
batch  1: total   5.8 GB, largest box adam (48%)
batch  8: total   7.5 GB, largest box adam (37%)
batch 32: total  13.3 GB, largest box activations (58%)
```

With small batches the optimizer state is the largest box, and a smaller batch cannot help much: at batch 1 the model still needs 5.8 GB. With a batch of 32, the activations take more than half, and accumulation or checkpointing are the right tools.

**Scenario.** The run dies with "out of memory" on a 12 GB GPU at batch 32. *What if* you cut the batch to 8? It fits (7.5 GB), but your learning rate was tuned for 32. Accumulate 4 pieces of 8 instead: the same gradient as a batch of 32, at the memory of 8.

## Example 9. Accumulation: equal to the big batch, if you weight it

The gradient of 100 rows, computed at once and in pieces of 32, 32, 32 and 4.

```python
import numpy as np

rng = np.random.default_rng(2)
X, y = rng.normal(size=(100, 2)), rng.normal(size=100)
w = np.zeros(2)

def grad(Xp, yp):                                     # gradient of the mean squared error of a linear model
    return 2 * Xp.T @ (Xp @ w - yp) / len(Xp)

full = grad(X, y)
cuts = [0, 32, 64, 96, 100]                           # pieces of 32, 32, 32 and 4 rows
parts = [grad(X[a:b], y[a:b]) for a, b in zip(cuts, cuts[1:])]
weighted = sum((b - a) / 100 * g for (a, b), g in zip(zip(cuts, cuts[1:]), parts))
plain = sum(parts) / len(parts)

print("whole batch     :", full.round(4))
print("weighted pieces :", weighted.round(4))
print("plain average   :", plain.round(4))
```

It prints:

```text
whole batch     : [-0.1015  0.2731]
weighted pieces : [-0.1015  0.2731]
plain average   : [-0.0871  0.5952]
```

Weighted by their share of the rows, the pieces give the same gradient to four digits. The plain average gives the last 4 rows as much weight as 32, and the second number is more than twice too large.

**Scenario.** A training script divides every piece's loss by the number of pieces. *What if* the dataset size is not a multiple of the piece size? Only the last step of each epoch is wrong, the curves look normal, and nobody notices. Exercise 7 makes you write the weighting.

## Example 10. Would a faster GPU help?

The stages of one training step, measured honestly (lesson 4), and three ways to spend money.

```python
step = {"load data": 0.30, "to GPU": 0.02, "forward": 0.06, "backward": 0.10, "optimizer": 0.02}   # seconds, measured
total = sum(step.values())
gpu = step["forward"] + step["backward"] + step["optimizer"]

def speedup(share, factor):
    return 1 / ((1 - share) + share / factor)

print(f"one step {total:.2f} s; the GPU works {gpu / total:.0%} of it")
print(f"a GPU 2x faster:        {speedup(gpu / total, 2):.2f}x")
print(f"a GPU 1000x faster:     {speedup(gpu / total, 1000):.2f}x")
print(f"loading 4x faster:      {speedup(step['load data'] / total, 4):.2f}x")
```

It prints:

```text
one step 0.50 s; the GPU works 36% of it
a GPU 2x faster:        1.22x
a GPU 1000x faster:     1.56x
loading 4x faster:      1.82x
```

The GPU works only 36 % of the time. Even an infinitely fast GPU would make training only about 1.56 times faster, because the 0.30 s of loading remain. Making the loading four times faster, with more workers or a better file format, gives more than any GPU.

**Scenario.** Your team proposes to rent a GPU that costs three times as much. *What if* you show these five numbers first? The answer is probably "no": fix the loader, measure again, and only then compare GPUs. Exercise 8 turns this into a function.

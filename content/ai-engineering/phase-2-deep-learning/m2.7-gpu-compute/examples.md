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

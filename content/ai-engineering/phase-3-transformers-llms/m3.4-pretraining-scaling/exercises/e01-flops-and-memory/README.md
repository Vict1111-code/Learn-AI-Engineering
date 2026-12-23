# E01. FLOPs, memory and GPU-hours
**Scenario.** Your manager asks: "How much would it cost to train our own model with a billion parameters?" Before anybody calls a cloud provider, you need four numbers: the parameters, the work in FLOPs, the memory, and the GPU-hours. All of them can be calculated on paper, in a few minutes. You write the calculator.

Only plain Python is needed. A FLOP is one addition or one multiplication.

**Task.**

- `hidden_size(d, multiple=256)`: the width of the gated feed-forward part. Two thirds of `4 * d`, rounded **up** to a multiple of `multiple`. This is your block from Module 3.2, with the larger multiple of big models.
- `parameters(d, layers, vocab, tied=True)`: for blocks like yours: per block `4 d² + 3 d · hidden + 2 d`, plus the token table, plus a second table for the output if `tied` is false, plus the last norm `d`.
- `training_flops(n, tokens)`: the rule of thumb `6 · n · tokens`. Two for the forward pass (one multiplication and one addition per parameter and token), and four for the backward pass.
- `attention_flops(layers, context, d, tokens)`: the work that the rule leaves out, the scores and the mixing of attention. In training: `6 · layers · context · d · tokens`. (It ignores the mask, so it is an upper limit.)
- `gpu_hours(flops, peak, utilization)`: `peak` is the speed of one GPU in FLOPs per second, `utilization` the share of it that you really reach. Raise `ValueError` if `utilization` is not between 0 and 1, with 0 not allowed.
- `training_memory_gb(n)`: 16 bytes per parameter, in gigabytes of 10⁹ bytes: 2 for the weights in bf16, 2 for the gradients, 4 for a copy of the weights in float32, and 4 + 4 for the two averages of AdamW. Activations are not included.
- `compute_optimal(flops)`: the rule from the Chinchilla paper, about 20 tokens per parameter. With `flops = 6 · n · tokens` and `tokens = 20 · n`, return `(n, tokens)`.

**What if** your model has a context of 8,192 tokens and `d` is only 2,048? Then the attention adds a lot to the rule of thumb. One test asks you to find out how much.

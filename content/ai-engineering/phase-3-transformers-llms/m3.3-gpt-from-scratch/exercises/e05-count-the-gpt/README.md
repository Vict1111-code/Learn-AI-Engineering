# E05. Count your GPT before you build it
**Scenario.** Your laptop has 16 GB of memory and a free evening. A classmate suggests "just make it bigger". Before you start a run that crashes after an hour, you want the parameter count, the memory and the share of the tables for every configuration on the list, computed in a second and without PyTorch.

Only plain Python is needed. The model is the GPT of lesson 1: a token table, `layers` blocks from Module 3.2 (rotary positions, so no position table, RMSNorm, gated feed-forward part, no biases) and a last RMSNorm.

**Task.**

- `hidden_size(d, multiple=8)`: two thirds of `4 * d`, rounded **up** to a multiple of `multiple`. For `d = 192` it is 512.
- `block_params(d)`: `4 d²` for attention, `3 · d · hidden` for the gated feed-forward part, and `2 d` for the two norms.
- `gpt_params(vocab, d, layers, tied=True)`: the token table `vocab · d`, a second table of the same size for the output if `tied` is false, all blocks, and the last norm `d`.
- `training_memory_mb(n, bytes_per_param=16)`: memory in megabytes of 10⁶ bytes for training with AdamW in float32: 4 bytes for the weights, 4 for the gradients and 4 + 4 for the two averages. Activations are not included.
- `table_share(vocab, d, layers, tied=True)`: the share of all parameters that sits in the table (or the two tables).
- `first_loss(vocab)`: the loss that an untrained model should have, `log(vocab)` in nats.

**Why this is a piece of the project.** Your project report must state the size of your model and why you chose it. These numbers are the first table of that report, and `gpt_params` must agree with `count` from E01.

**What if** your vocabulary is 50,000 instead of 4,096, with `d = 192` and 4 blocks? Then more than 80% of the model is the table. Most of the memory goes to looking up tokens, and little to the blocks that do the thinking. For small models, a small vocabulary is often the better deal.

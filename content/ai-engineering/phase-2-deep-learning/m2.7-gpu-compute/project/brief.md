# Project: The Memory Budget Calculator

## The real problem
Your team pays for GPUs by the hour. Too much of that time is spent on runs that stop with "out of memory", or on machines that are far too large. You are asked for a tool that answers, **before anything is rented**: does this training fit, with which batch size, in which way, for how long, and for how much money? The answer must come with a proof that the tool can be trusted.

## What you build
A **public** repository `gpu-budget`, or a folder `m2.7-gpu-budget/` in your solutions repo.

### Part A: the calculator
`budget.py`, a command-line tool, and `budgetlib/`, the functions behind it:
1. **Input:** a small YAML or JSON file with a list of layers (type and sizes), the shape of one example, the batch, the optimizer, the precision, the pieces for accumulation and the checkpoint segment.
2. **Parameters:** counted from the layer list, not typed in by hand. Support at least linear, convolution, batch norm, layer norm, embedding, ReLU and tanh.
3. **Activations:** from simple rules. Linear, convolution and normalization keep their *input*. ReLU and tanh keep their *output*. The same tensor is counted once.
4. **Output:** a table with the four boxes and the total, the share of each box, whether it fits on a given GPU with a 15% reserve, and the largest batch that fits.
5. **Advice:** if it does not fit, the tool names what helps *in this case*, with the new totals. It must never suggest a smaller batch when the first three boxes alone are too large.

### Part B: proof on the CPU
With your E03 tool, compare the estimate with what PyTorch really stores, for **three different models**: your MLP, your `SmallResNet` from Module 2.4, and one of your choice with layer norm or an embedding.

| | My estimate | Measured on the CPU | Error |
|---|---|---|---|
| MLP `[784, 256, 256, 10]`, batch 128 | 0.66 MB | 0.66 MB | 0% |
| `SmallResNet(1, 10)`, 28x28 pixels, batch 128 | 61.45 MB | 63.06 MB | -2.6% |
| 6 feed-forward blocks with layer norm, 64 tokens, batch 16 | 18.87 MB | 18.92 MB | -0.3% |

Your error must be **below 10%** for all three. Explain the largest one: which tensors did your rules miss?

### Part C: proof on a GPU
Use a free GPU notebook or any GPU you can reach.
1. Compare your total with `torch.cuda.max_memory_allocated()` for the same three models and two batch sizes each. Run at least three full steps, and reset the counter before you begin.
2. Find the real largest batch for one model by trying, and compare it with your prediction.
3. Measure one step with a correct clock: in `float32`, with mixed precision, with 4 pieces, and with checkpointing. One table with time and peak memory.
4. Profile one step and name the three most expensive operations.

**These numbers do not exist in the brief, because this course was built without a GPU.** Report what you find, also if it disagrees with the lessons. If you cannot get a GPU at all, say so in the README, do points 3 and 4 on the CPU, and explain which of your conclusions remain unproved. You lose some points for this, but an honest gap costs far less than an invented number.

### Part D: a decision
`DECISION.md`, one page, for a team that wants to train a model of your choice with 100 to 500 million parameters. Use your tool. Which of three GPUs of different sizes do you recommend, with which settings, for how many hours, and at what price? Look up the prices on the day, and give the source and the date. Say what would change your mind.

### Tests
At least 12 meaningful pytest tests, including: the parameter count equals PyTorch's for each layer type; the total grows in a straight line with the batch; the first three boxes do not depend on the batch; the largest batch fits and one more does not; mixed precision can need more; the advice for a model that cannot fit with any batch; and unknown layers or units give an error that a person can understand.

## Out of scope
Several GPUs, attention layers and the KV cache (Phase 3), and other frameworks.

## Hints
- Begin with one linear layer and one ReLU. Get this exactly right before you add the next type.
- The residual network has shortcuts. Which tensors are used twice?
- On the GPU, the first call of anything is special. Run one step before you measure.
- Free notebook GPUs are not always available and differ in type. Print the name of the GPU in every log.
- Your tool will be wrong for some model. Finding this model yourself is the best part of your README.

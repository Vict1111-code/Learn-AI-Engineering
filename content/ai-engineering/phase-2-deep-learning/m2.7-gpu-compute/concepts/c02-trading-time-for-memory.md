---
id: c02
title: "Trading time for memory: accumulation and checkpointing"
minutes: 60
---

## In plain words

A small pot cannot cook rice for fifty people at once, but it can cook five pots of ten, one after the other, and the guests get exactly the same meal. Gradient accumulation does that: small pieces of the batch, added up before the one update. Checkpointing is like not keeping every cooked dish on the table: you throw some away and cook them again when you need them. Both give the same result and cost only extra time. Remember: when memory is short, you can usually pay with time instead.

## Concept

If the activations do not fit, you have two clean tricks. **Gradient accumulation**: send the batch through in small pieces and add up the gradients before the step. **Gradient checkpointing**: throw most activations away and compute them again when the backward pass needs them. Both give you *exactly* the same gradients as before (with one exception, batch norm), and both cost only time. They are independent, so you can combine them. Almost every large model is trained with at least one of them.

## Deep dive

**Accumulation.** The gradient of a batch is the mean of the gradients of its rows. So compute it in pieces and add. `backward()` already adds, as you know from your own engine. Two details decide:

- Scale each piece by its share, `rows in the piece / rows in the batch`. Otherwise the gradient is too large by the number of pieces.
- Zero the gradients once per *batch*. Clip and step once, at the end.

**What does it cost?** Almost no additional calculation: every row still goes through once. But small pieces use the GPU less well, so it is usually somewhat slower than one large batch that fits. Measure it.

**The exception is batch norm.** It computes its mean from each small piece, so the result differs from one large batch. LayerNorm does not care. With batch norm, keep the pieces large, or change the normalization.

**When accumulation cannot help:** if the first three boxes are too large, or if not even one row fits.

**Checkpointing.** The word has nothing to do with saving files. Cut the network into segments. In the forward pass, keep only the *input* of each segment. In the backward pass, run each segment again, just before its gradients are needed.

**How large should a segment be?** With `n` equal layers in segments of `k`, you keep `n/k` inputs, and while you work on one segment, its `k` activations. The sum is smallest near `k = sqrt(n)`. With 100 layers, about 20 units of memory instead of 100. In practice, people simply use one transformer block per segment.

**What does it cost?** One additional forward pass. A backward pass takes about twice as long as a forward pass, so a step takes about a third longer. That is the theory. Your measurement decides.

**Randomness.** Dropout must drop the same values in both runs. PyTorch saves the random state and restores it. If you use your own random generator inside the block, you must take care of it yourself.

**In PyTorch:** `checkpoint(block, x, use_reentrant=False)`. Always write the last argument out. The older variant has traps, for example when the input needs no gradient.

**Which one first?** Try in this order, because each step costs more than the one before: `inference_mode` for all evaluation, a sensible batch size, mixed precision (next lesson), accumulation, checkpointing, a smaller model or a larger GPU.

**The order of the batch size.** Reducing the batch *without* accumulation changes the training: the gradients are noisier, and the best learning rate is different. Sometimes this is fine. Then it is a decision, and not a side effect.

## Technical example

A network with 16 blocks. We measure what is kept, check that the gradients do not change, and time one step on the CPU. On a GPU the times would be different, and the memory would be the same.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import time
import torch
import torch.nn.functional as F
from torch import nn
from torch.utils.checkpoint import checkpoint

torch.manual_seed(0)
first, last = nn.Linear(64, 512), nn.Linear(512, 10)
blocks = nn.ModuleList([nn.Sequential(nn.Linear(512, 512), nn.ReLU(), nn.Linear(512, 512), nn.ReLU()) for _ in range(16)])
parts = nn.ModuleList([first, blocks, last])
X, y = torch.randn(256, 64), torch.randint(0, 10, (256,))

def forward(x, segment):
    x = first(x)
    if segment == 0:
        for block in blocks:
            x = block(x)
    else:
        for s in range(0, 16, segment):
            def run(z, s=s):
                for block in blocks[s:s + segment]:
                    z = block(z)
                return z
            x = checkpoint(run, x, use_reentrant=False)
    return last(x)

def step(pieces, segment):
    parts.zero_grad()
    peak = 0
    for x_part, y_part in zip(X.chunk(pieces), y.chunk(pieces)):
        sizes, alive, known = {}, [], {p.untyped_storage().data_ptr() for p in parts.parameters()}
        def pack(t):
            s = t.untyped_storage()
            if s.data_ptr() not in known:
                sizes[s.data_ptr()] = s.nbytes()
            alive.append(t)
            return t
        with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
            loss = F.cross_entropy(forward(x_part, segment), y_part) * len(x_part) / len(X)
        loss.backward()
        peak = max(peak, sum(sizes.values()))
    return peak, torch.cat([p.grad.flatten().clone() for p in parts.parameters()])

reference = step(1, 0)[1]
for name, pieces, segment in (("whole batch", 1, 0), ("4 pieces", 4, 0), ("checkpoint, 1 block", 1, 1),
                              ("checkpoint, 4 blocks", 1, 4), ("both", 4, 4)):
    kept, grad = step(pieces, segment)
    start = time.perf_counter()
    for _ in range(5):
        step(pieces, segment)
    ms = (time.perf_counter() - start) / 5 * 1000
    print(f"{name:<21} kept {kept / 1e6:5.2f} MB   same gradient: {torch.allclose(grad, reference, atol=1e-6)}   {ms:4.0f} ms")
```

Running it prints something like this (your times will differ):

```
whole batch           kept 17.38 MB   same gradient: True     93 ms
4 pieces              kept  4.40 MB   same gradient: True    132 ms
checkpoint, 1 block   kept  8.99 MB   same gradient: True    131 ms
checkpoint, 4 blocks  kept  2.70 MB   same gradient: True    113 ms
both                  kept  0.73 MB   same gradient: True    130 ms
```

The memory falls from 17 MB to well under 1 MB, and the gradients stay the same. One honest remark about the numbers: "kept" is what remains after the *forward* pass. While the backward pass works on a segment, the activations of that one segment exist as well. With 4 blocks per segment, these are up to a quarter of the original 17 MB. So the true peak with checkpointing is about "kept" plus one segment.

## Real-life scenario

A group trains a model for satellite images of fields. Their images are 1,024 pixels wide, and only 2 fit on the GPU. With batches of 2, batch norm is unstable and the results are poor. They consider a machine that costs four times as much. What if they combine three things? Checkpointing per block lets 6 images fit. Accumulation over 4 pieces makes batches of 24. Changing batch norm to group norm removes the dependence on the small pieces. One training takes 40% longer, on the hardware they have. They buy the larger machine a year later, for a different reason: time.

## Common mistakes

- Forgetting to scale the loss of each piece.
- `zero_grad()` or `step()` inside the inner loop.
- Clipping each piece instead of the finished gradient.
- Accumulating with batch norm and expecting the same result.
- Counting pieces as steps in the learning-rate schedule.

## Check yourself

1. You accumulate 8 pieces and forget to scale. What happens with SGD, and what with Adam?
2. A network has 64 equal blocks. Which segment length do you try first?
3. What if not even one image fits, although the first three boxes are small? Which of the two tricks can help?
4. Your schedule is planned for 10,000 steps. You now accumulate over 4 pieces. When do you call `scheduler.step()`?

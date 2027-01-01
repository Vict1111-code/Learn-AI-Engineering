---
id: c03
title: "Mixed precision: half the bits, handled with care"
minutes: 60
---

## In plain words

Imagine writing prices in a notebook with only three digits per number. ₦1,250 is fine, but ₦0.0004 becomes 0, and ₦1,250 plus ₦0.0004 is still ₦1,250. Sixteen-bit numbers are such a small notebook: twice as fast and half the space, but very small numbers vanish and tiny changes are lost. Mixed precision writes most numbers in the small notebook, and keeps the important ones (the weights and the sums) in the big one. Remember: 16 bits are safe for most work, but the weights and their updates stay in 32 bits.

## Concept

A `float32` number takes 32 bits. Networks rarely need so much accuracy. With 16 bits, the activations take half the space, less data has to travel, and modern GPUs calculate much faster with them. But 16 bits have limits: very small numbers become zero, very large ones become infinite, and adding a tiny number to a large one changes nothing. **Mixed precision** uses 16 bits where it is safe, and 32 where it matters. PyTorch decides this per operation. You need to know what it does, because when it goes wrong, it goes wrong silently.

## Deep dive

**Two kinds of 16 bits.**

| | Largest | Smallest above zero | Accuracy | Remark |
|---|---|---|---|---|
| `float32` | about 3e38 | about 1e-45 | about 7 digits | the reference |
| `float16` | 65,504 | about 6e-8 | about 3 digits | small range, needs loss scaling |
| `bfloat16` | about 3e38 | about 1e-40 | about 2 digits | same range as `float32`, less accurate |

`bfloat16` is simpler and is the first choice, *if* your GPU supports it in hardware. Newer NVIDIA GPUs do. Some of the older ones that you get for free in notebooks do not, or only slowly. Ask with `torch.cuda.is_bf16_supported()`, and measure.

**Autocast.** `with torch.autocast("cuda", dtype=torch.bfloat16):` around the forward pass and the loss. Matrix products and convolutions run in 16 bits. Sums, softmax and losses stay in 32. The backward pass is *outside* the block and uses the matching types by itself.

**The weights stay in `float32`.** This is the most important rule. An update is often a thousand times smaller than the weight. In `bfloat16`, `1 + 0.001` is exactly 1: the update is lost, and the training stands still without an error. So never call `model.half()` and then train with a normal optimizer.

**Loss scaling, only for `float16`.** Small gradients would become 0. So multiply the loss by a large number, for example 65,536, and divide the gradients again in `float32` before the step. If something becomes infinite, skip the step and halve the factor. If all goes well for a long time, double it. `torch.amp.GradScaler` does this. You build one in E04.

**Clipping with a scaler.** First `scaler.unscale_(optimizer)`, then clip, then `scaler.step(optimizer)` and `scaler.update()`. If you clip before dividing, you clip numbers that are 65,536 times too large, and your updates become practically zero.

**What do you save?** Activations: half. Gradients and optimizer: nothing, they stay in 32 bits. And there is a price: PyTorch keeps 16-bit *copies* of the weights during the forward pass. For a small model with many weights and few activations, mixed precision can need **more** memory. The example shows it.

**What do you gain in speed?** On suitable GPUs often a lot, but it depends on the GPU, the model and the batch. I cannot give you an honest number here, because this course was built without a GPU. Measuring it is part of your project.

**Your own `eps`.** `1e-8` is zero in `float16`. Look for such constants in your code, as in Module 2.6.

**Check the result.** Train the same model for a few hundred steps in 32 bits and in mixed precision with the same seed. The curves will not be identical, but they must lie close together.

## Technical example

The limits as numbers, and then the memory surprise on two models.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from torch import nn

small = torch.tensor([1e-4, 1e-7, 1e-9])
print("float16 of 1e-4, 1e-7, 1e-9:   ", [f"{v:.0e}" for v in small.to(torch.float16).tolist()])
print("scaled by 65536 and back:      ", [f"{v:.0e}" for v in ((small * 65536).to(torch.float16).float() / 65536).tolist()])
print("60000 + 10000 in float16:      ", (torch.tensor(60000.0).half() + torch.tensor(10000.0).half()).item())
for t in (torch.float32, torch.float16, torch.bfloat16):
    print(f"1 + 0.001 in {str(t)[6:]:<10}         ", round((torch.ones(1, dtype=t) + torch.tensor(0.001, dtype=t)).item(), 4))

def kept(model, x, half):
    sizes, alive, known = {}, [], {p.untyped_storage().data_ptr() for p in model.parameters()}
    def pack(t):
        s = t.untyped_storage()
        if s.data_ptr() not in known:
            sizes[s.data_ptr()] = s.nbytes()
        alive.append(t)
        return t
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
        with torch.autocast("cpu", dtype=torch.bfloat16, enabled=half):
            out = model(x).sum()
    return sum(sizes.values()) / 1e6

wide = nn.Sequential(*[layer for _ in range(8) for layer in (nn.Linear(1024, 1024), nn.ReLU())])
conv = nn.Sequential(nn.Conv2d(3, 64, 3, padding=1), nn.ReLU(), nn.Conv2d(64, 64, 3, padding=1), nn.ReLU(), nn.Conv2d(64, 64, 3, padding=1), nn.ReLU())
for name, model, x in (("8 wide layers, batch 64", wide, torch.randn(64, 1024)), ("3 conv layers, batch 16", conv, torch.randn(16, 3, 64, 64))):
    print(f"{name}: kept {kept(model, x, False):5.1f} MB in 32 bits, {kept(model, x, True):5.1f} MB with autocast")
```

Running it prints:

```text
float16 of 1e-4, 1e-7, 1e-9:    ['1e-04', '1e-07', '0e+00']
scaled by 65536 and back:       ['1e-04', '1e-07', '1e-09']
60000 + 10000 in float16:       inf
1 + 0.001 in float32             1.001
1 + 0.001 in float16             1.001
1 + 0.001 in bfloat16            1.0
8 wide layers, batch 64: kept   2.4 MB in 32 bits,  15.9 MB with autocast
3 conv layers, batch 16: kept  51.1 MB in 32 bits,  25.7 MB with autocast
```

The first four lines are the whole theory: what is lost, how scaling saves it, where it overflows, and why weights stay in 32 bits. The last two lines are the surprise. The convolutions save almost half. The wide layers need several times *more*, because the 16-bit copies of 8 million weights are much larger than the activations they save. With a larger batch, this turns around. Calculate before you believe.

## Real-life scenario

A student fine-tunes a model on a free notebook GPU. To save memory, he converts everything with `model.half()`. The loss goes down a little and stops. He tries four learning rates in three days. What if he compared the weights before and after 100 steps? Most of them have not changed by a single bit. The updates were too small for 16 bits and were rounded away. With autocast and weights in 32 bits, the same script learns on the first try. The memory was enough after all: he had simply forgotten to switch off gradients in his evaluation.

## Common mistakes

- `model.half()` for training.
- `float16` without a scaler, or `bfloat16` with one that is not needed.
- Clipping before `unscale_`.
- Calling `backward()` inside the autocast block.
- Assuming that mixed precision always saves memory.

## Check yourself

1. Why does `bfloat16` need no loss scaling?
2. A weight is 0.5 and the update is 0.0002. What happens in `bfloat16`, and what in `float32`?
3. What if the scaler halves its factor at every single step? What does that tell you?
4. For which of these does mixed precision save the most: a large batch of photos in a small CNN, or one short text in a model with a billion weights?

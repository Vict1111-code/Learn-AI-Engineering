---
id: c01
title: "Where the memory goes: four boxes"
minutes: 60
---

## In plain words

Packing for a long bus trip, you know your bag has four things in it: your clothes, a spare set, a bag of snacks for the road, and the things you pick up on the way. If the bag will not close, you first ask which of the four is too big, then you fix that one. Training memory is the same: the weights, their gradients, the optimizer's notes, and the in-between results of the forward pass. You can work out each one on paper before you pay for a GPU. Remember: find the box that is too big first, because each box has its own fix.

## Concept

"CUDA out of memory" is the most common error in deep learning, and most people treat it by guessing: halve the batch, try again. You can do better. The memory of a training run consists of four boxes: the **weights**, the **gradients**, the **optimizer state**, and the **activations**, the results of the forward pass that are kept for the backward pass. You can estimate all four on paper in two minutes. Then you know which box is too large, and each box has its own remedy.

## Deep dive

**Box 1: weights.** Parameters times bytes per number. `float32` takes 4 bytes, `float16` and `bfloat16` take 2. One billion parameters are 4 GB in `float32`.

**Box 2: gradients.** One number per weight, so the same size again. They exist from the first `backward()` until `zero_grad()`.

**Box 3: optimizer.** Plain SGD keeps nothing, momentum one number per weight, Adam two. With Adam the first three boxes together take **16 bytes per parameter**. This part does not depend on the batch size. If it alone does not fit, a smaller batch cannot help you.

**Box 4: activations.** Every layer keeps what its backward pass will need: a linear or convolution layer its *input*, a ReLU, tanh or softmax its *output*. This box grows with the batch size, the length of a text, the area of an image, and the depth. For images and long texts it is usually the largest one.

**Shared memory counts once.** The output of a ReLU is also the input of the next layer. It is the same tensor, stored once. If you count per layer, count each tensor once.

**Prediction is much cheaper.** No gradients, no optimizer, and under `torch.inference_mode()` no activations are kept. The weights and a little working space are enough, roughly 20% on top. Language models that write long texts need more, for the KV cache of Module 3.6.

**What the paper does not show.** The GPU software itself takes from several hundred megabytes to more than one gigabyte. Some operations need temporary space. And memory becomes **fragmented**: many small gaps, none large enough. So leave a reserve of 10 to 20%.

**Two different numbers.** `torch.cuda.memory_allocated()` counts your tensors. `memory_reserved()` counts what PyTorch has taken from the GPU and keeps for later. `nvidia-smi` shows the second, plus the software. So a full `nvidia-smi` does not prove that you need it all. The number you want is `torch.cuda.max_memory_allocated()`, the peak.

**When does it break?** Often not in step 1. Adam creates its state in the first `optimizer.step()`. A longer text or a larger image may come in step 500. Test with the *largest* batch that can occur, and run at least three full steps.

**A leak** shows as memory that grows with every step. The usual reason you know from Module 2.1: something like `total += loss` keeps every graph alive.

**You can check box 4 without a GPU.** PyTorch has hooks that report every tensor stored for the backward pass. On your laptop's CPU they are the same tensors with the same sizes. In Exercise E03 you build this measuring tool.

## Technical example

A small CNN for 64 by 64 colour images. First the estimate on paper, then the measurement.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from torch import nn

model = nn.Sequential(
    nn.Conv2d(3, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(),
    nn.Conv2d(32, 64, 3, stride=2, padding=1), nn.BatchNorm2d(64), nn.ReLU(),
    nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(64, 10))
batch = 32
x = torch.randn(batch, 3, 64, 64)

per_image = {
    "input of conv 1": 3 * 64 * 64,
    "input of norm 1": 32 * 64 * 64,
    "result of relu 1, input of conv 2": 32 * 64 * 64,
    "input of norm 2": 64 * 32 * 32,
    "result of relu 2": 64 * 32 * 32,
}
paper = batch * 4 * sum(per_image.values())

sizes, alive = {}, []
known = {t.untyped_storage().data_ptr() for t in [*model.parameters(), *model.buffers()]}

def pack(t):
    s = t.untyped_storage()
    if s.data_ptr() not in known:
        sizes[s.data_ptr()] = s.nbytes()
    alive.append(t)
    return t

with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
    loss = model(x).sum()

params = sum(p.numel() for p in model.parameters())
print(f"weights, gradients and Adam: {16 * params / 1e6:6.2f} MB for {params:,} parameters")
print(f"activations on paper:        {paper / 1e6:6.2f} MB")
print(f"activations measured:        {sum(sizes.values()) / 1e6:6.2f} MB")
for name, n in per_image.items():
    print(f"   {name:<34} {batch * 4 * n / 1e6:5.1f} MB")
```

Running it prints:

```text
weights, gradients and Adam:   0.32 MB for 20,234 parameters
activations on paper:         51.90 MB
activations measured:         51.91 MB
   input of conv 1                      1.6 MB
   input of norm 1                     16.8 MB
   result of relu 1, input of conv 2   16.8 MB
   input of norm 2                      8.4 MB
   result of relu 2                     8.4 MB
```

The estimate is right to a fraction of a percent. Look at the proportions: this little network has 0.3 MB of weights with everything that belongs to them, and 52 MB of activations. If it does not fit, a smaller optimizer is no help at all. Smaller images, a smaller batch, or the trick from the next lesson are.

## Real-life scenario

A team wants to fine-tune a model with 3 billion parameters on a GPU with 24 GB. The file has 6 GB in `float16`, "so there is plenty of space". They rent the machine for a week. What if somebody had done the sum? With plain Adam: 3 billion times 16 bytes are 48 GB, before the first example. It cannot work with *any* batch size. The two-minute calculation would have led them directly to the options that do: train only small added parts of the model (you will learn LoRA later), an optimizer with less state, or a larger GPU for two days instead of a small one for seven.

## Common mistakes

- Planning with the size of the file.
- Halving the batch when the first three boxes are the problem.
- Testing only the first step.
- Reading `nvidia-smi` as "what my model needs".
- Forgetting `inference_mode()` during prediction.

## Check yourself

1. A model has 50 million parameters. How much do boxes 1 to 3 need with Adam? And with SGD without momentum?
2. You double the height and the width of the images. By what factor do the activations grow?
3. What if the run breaks in the first `optimizer.step()`, although the backward pass was fine?
4. Why does a ReLU after a linear layer add only one new tensor and not two?

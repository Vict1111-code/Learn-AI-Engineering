---
id: c01
title: "Tensors: shapes, types and places"
minutes: 75
---

## In plain words

A crate of eggs has a shape: so many rows, so many eggs in a row. If a buyer asks for "30 eggs" and you hand over a crate turned sideways, the count is still right, but the rows are not what she expected. Tensors are crates of numbers, and the shape says how they are arranged. Most mistakes in deep learning code are crates turned the wrong way. The worst ones do not fail; they just mix up rows with columns and give a wrong answer quietly. The one thing to remember: say the shape of every array out loud before you trust a result.

## Concept

A **tensor** is a NumPy array with two extra abilities: it can live on a GPU, and it can record what happens to it so that gradients can be computed. Everything you know from Module 0.1 still works. What changes is the price of a mistake. In PyTorch, most bugs are **shape bugs**, and the dangerous ones do not crash. They return a number of the right type and the wrong meaning. This lesson gives you the habits that catch them.

## Deep dive

**Three questions for every tensor.** What is its *shape*? What is its *dtype*? On which *device* is it? When something fails, print these three first: `print(x.shape, x.dtype, x.device)`.

**Name the axes.** Write the meaning, not only the size: `x  # (B, T, D)`. Common letters are `B` for batch, `C` channels, `H` and `W` height and width, `T` time or tokens, `D` features. PyTorch wants images as `(B, C, H, W)`, while most image files load as `(H, W, C)`.

**Broadcasting is helpful and dangerous.** Shapes are compared from the right. Sizes must be equal, or one of them must be 1, or missing. So `(B, 1)` minus `(B,)` does not fail. It gives `(B, B)`: every prediction minus every target. The mean of that is a number, and it goes down during training.

**`view`, `reshape`, `permute`.** The first two keep the order of the numbers in memory and only cut them into rows differently. `permute` and `transpose` really exchange axes. If you use `reshape` to turn `(H, W, C)` into `(C, H, W)`, the shape is right and the picture is confetti. The rule: **`reshape` to merge or split neighbouring axes, `permute` to reorder them.** Some results of `permute` cannot be used with `view`. The error message tells you, and `reshape` or `.contiguous()` solves it.

**`dim=` is the axis that disappears.** `x.sum(dim=1)` on `(B, D)` gives `(B,)`. Add `keepdim=True` to keep it as `(B, 1)`, which is what you need for dividing afterwards. For `softmax(dim=...)`, `dim` is the axis that adds up to 1.

**Types.** Floats are `float32` by default, while NumPy uses `float64`. Mixing them in a matrix product raises an error, so convert at the border: `torch.tensor(a, dtype=torch.float32)`. Class labels for cross-entropy must be `int64`.

**Shared memory.** `torch.from_numpy(a)` and `a.view(...)` do *not* copy. Changing one changes the other. `torch.tensor(a)` and `.clone()` copy.

**Devices.** All tensors in one operation must be on the same device. Choose it once, at the top of the program, and move the model and every batch:

`device = "cuda" if torch.cuda.is_available() else "cpu"`

On a Mac with Apple silicon the name is `"mps"`. Moving data between CPU and GPU is slow, so do not call `.item()` or `print(loss)` in every step of a fast loop.

**`einsum` when it gets complicated.** `torch.einsum("btd,bsd->bts", q, k)` says exactly which axes meet and which survive. It is longer to learn and much easier to check. You will like it in Module 3.2.

## Technical example

Two silent bugs. The first trains the same model with and without the missing `squeeze`. The second turns an image into confetti.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch

torch.manual_seed(0)
X = torch.randn(200, 3)
y = X @ torch.tensor([2.0, -1.0, 0.5]) + 3 + 0.1 * torch.randn(200)      # (200,)

def train(squeeze):
    model = torch.nn.Linear(3, 1)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    losses = []
    for _ in range(300):
        pred = model(X)                                   # (200, 1)
        if squeeze:
            pred = pred.squeeze(1)                        # (200,)
        loss = ((pred - y) ** 2).mean()
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        losses.append(loss.item())
    return losses[0], losses[-1], model.weight.detach().flatten()

print("true weights       [2.0, -1.0, 0.5]")
for squeeze in (True, False):
    first, last, w = train(squeeze)
    print("with squeeze   " if squeeze else "without squeeze", [round(v, 1) + 0.0 for v in w.tolist()], f"loss {first:.1f} -> {last:.2f}")

image = torch.arange(2 * 2 * 3).view(2, 2, 3)             # (H, W, C): pixel (0, 0) has colours 0, 1, 2
print("first channel, permute:", image.permute(2, 0, 1)[0].tolist())
print("first channel, reshape:", image.reshape(3, 2, 2)[0].tolist())
```

Running it prints:

```text
true weights       [2.0, -1.0, 0.5]
with squeeze    [2.0, -1.0, 0.5] loss 13.9 -> 0.01
without squeeze [0.0, 0.0, 0.0] loss 13.8 -> 5.23
first channel, permute: [[0, 3], [6, 9]]
first channel, reshape: [[0, 1], [2, 3]]
```

Without the `squeeze`, the loss fell and then stopped. The model learned to ignore the inputs and answer with the average, because each prediction is compared with *all* targets. PyTorch's own `mse_loss` prints a warning in this case. Your own formula does not. In the second part, `reshape` mixed values of all three colours into the "first channel".

## Real-life scenario

A hospital team trains a network on skin photos. The accuracy is poor but better than chance, so they collect more photos for two months. What if one of them had drawn a single training image from inside the loop? They would have seen coloured noise: the loader used `reshape` instead of `permute`. The network was learning from overall brightness only. The habit that prevents this costs one minute: **look at one batch exactly as the model receives it.**

## Common mistakes

- `(B, 1)` against `(B,)` in a loss.
- `reshape` where `permute` is needed.
- Forgetting `keepdim=True` before a division.
- `softmax` over the batch instead of the classes.
- Testing with equal sizes, such as 4 rows and 4 features, which hides exactly these bugs.

## Check yourself

1. What is the shape of `a - b` for `a (8, 1, 5)` and `b (7, 1)`?
2. `x` is `(B, T, D)`. You want `(B*T, D)`. `reshape` or `permute`? And for `(B, D, T)`?
3. What if you call `softmax(dim=0)` on a batch with a single row? What would every probability be?
4. Why is a test with shapes 2, 3, 5 and 7 better than one with 4, 4 and 4?

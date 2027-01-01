---
id: c03
title: "Augmentation and transfer learning: more from few images"
minutes: 75
---

## In plain words

A new worker at a fabric shop learns to recognise ankara prints. If the boss shows her each cloth only once, folded the same way, she learns the fold. If he shows the same cloth turned, shifted and under different lights, she learns the pattern itself. That is augmentation. Transfer learning is hiring someone who already worked at another cloth shop: she already knows threads and colours, and only has to learn your prices and names. The one thing to remember: change what should not matter, and borrow what someone else already learned, then check that both really helped.

## Concept

Real projects rarely have a million labelled images. They have two hundred. Two methods help. **Augmentation** makes new training images from old ones: flip, shift, crop, change the light. The label stays the same, so the network learns what does *not* matter. **Transfer learning** begins with a network that was trained on another, larger dataset. It already knows edges, textures and shapes, and you only teach it the last step. Both are standard practice, and both can disappoint. This lesson shows you when.

## Deep dive

**Augment with changes that could really happen.** Ask: "would a person still give the same label, and could this image arrive in real use?" A mirrored shoe is still a shoe. A mirrored letter "b" is a "d". A chest X-ray turned upside down never arrives.

**Only for training.** Validation and test images stay as they are. The training loss becomes higher, because the task is harder. Judge by the validation score.

**Start small.** Random crop with some padding and a horizontal flip are good first steps for photos. Then add brightness and contrast. In PyTorch use `torchvision.transforms.v2`, and look at twenty augmented images before you train.

**Transfer in two steps.**

1. **Feature extraction.** Freeze the whole network, replace the last layer, and train only that. This is fast and hard to break, and it is a good first result.
2. **Fine-tuning.** Unfreeze some or all layers and continue with a *small* learning rate, typically 10 to 100 times smaller than for the new layer. The last blocks are the most specialized, so unfreeze from the end.

**Three details that cause most failures.**

- **Use the same preprocessing** as in the original training: image size, colour order, mean and standard deviation. In torchvision, `weights.transforms()` gives you exactly this.
- **Frozen batch norm must stay in evaluation mode.** `requires_grad = False` does not stop its running averages from changing.
- **Different learning rates** for the old and the new part.

**What decides whether transfer helps?**

| | Few own images | Many own images |
|---|---|---|
| Similar to the original data | Extract features, or fine-tune gently | Fine-tune everything |
| Very different | Try both, expect less | Fine-tune, or train from zero |

It also depends on how *broad* the original training was. A network trained on a thousand kinds of objects has general features. One trained on five kinds of shoes knows shoes.

**Always keep two baselines:** the same network from zero, and a simple model on raw pixels or on the extracted features. Without them you cannot say that transfer helped.

**Licences and origins.** Pretrained weights have licences, and the images behind them have a history. Read the model card before you use weights in a product.

**You will do this with language models too.** Fine-tuning a language model, later in this course, is the same idea: general knowledge first, your task second, small steps.

## Technical example

A network learns the digits 0 to 4 from about 900 images. Then it must learn 5 to 9 from only 3, 10 or 50 examples each. We compare training from zero, frozen features, and fine-tuning, each with 3 seeds.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import copy
import torch
from sklearn.datasets import load_digits
from torch import nn

X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8), torch.tensor(y)

def body():
    return nn.Sequential(
        nn.Conv2d(1, 32, 3, padding=1), nn.ReLU(), nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(64, 64, 3, padding=1), nn.ReLU(), nn.AdaptiveMaxPool2d(2), nn.Flatten())

def fit(model, X, y, steps, groups):
    optimizer = torch.optim.Adam(groups)
    for _ in range(steps):
        i = torch.randint(0, len(y), (32,))
        optimizer.zero_grad()
        nn.functional.cross_entropy(model(X[i]), y[i]).backward()
        optimizer.step()

torch.manual_seed(0)
old, base = y < 5, body()
first = nn.Sequential(base, nn.Linear(256, 5))
fit(first, X[old], y[old], 400, [{"params": first.parameters(), "lr": 0.002}])

X_new, y_new = X[~old], y[~old] - 5
rows = torch.stack([torch.where(y_new == c)[0][:50] for c in range(5)])      # up to 50 per class for training
test = torch.ones(len(y_new), dtype=torch.bool)
test[rows.flatten()] = False

print("images per class   from zero   frozen   fine-tuned")
for n in (3, 10, 50):
    few, line = rows[:, :n].flatten(), []
    for how in ("zero", "frozen", "fine-tuned"):
        scores = []
        for seed in range(3):
            torch.manual_seed(seed)
            b = body() if how == "zero" else copy.deepcopy(base)
            model = nn.Sequential(b, nn.Linear(256, 5))
            groups = [{"params": model[1].parameters(), "lr": 0.002}]
            if how != "frozen":
                groups.append({"params": b.parameters(), "lr": 0.002 if how == "zero" else 0.0002})
            fit(model, X_new[few], y_new[few], 150, groups)
            scores.append((model(X_new[test]).argmax(1) == y_new[test]).float().mean().item())
        line.append(sum(scores) / 3)
    print(f"{n:>16}   {line[0]:>9.2f}   {line[1]:>6.2f}   {line[2]:>10.2f}")
```

Running it prints something close to this:

```
images per class   from zero   frozen   fine-tuned
               3        0.82     0.85         0.85
              10        0.87     0.87         0.87
              50        0.96     0.91         0.92
```

With 3 images per class, the old knowledge helps a little. With 10, all three are about equal. With 50, starting from zero *wins*, because the features for 0 to 4 are not the best ones for 5 to 9, and the small learning rate holds the network close to them. The original training was small and narrow. Networks pretrained on millions of varied images usually give a far larger advantage, but the table shows the rule: **measure, do not assume.**

## Real-life scenario

A seed company wants to recognize 8 plant diseases and has 60 photos of each. One engineer uses a network pretrained on everyday photos, freezes it, and trains a new last layer in ten minutes. A second trains from zero for two days. What if the first had normalized the images in the usual way for *their* data instead of the network's own? She would have reported that "transfer learning does not work for plants". She did exactly that, in fact, until a colleague asked where the mean and standard deviation came from. With the right preprocessing, her ten-minute model became the baseline that everything else had to beat.

## Common mistakes

- Augmenting the validation images.
- Augmentations that change the label or never occur in reality.
- Wrong preprocessing for the pretrained weights.
- One large learning rate for everything.
- Reporting transfer learning without a "from zero" baseline.

## Check yourself

1. You classify handwritten letters. Which common augmentation must you leave out?
2. Why does a frozen network still change if you call `model.train()`?
3. What if your images are X-rays and the pretrained network has only seen holiday photos? What do you try, in which order?
4. In the table above, why might fine-tuning with 50 images improve with a larger learning rate?

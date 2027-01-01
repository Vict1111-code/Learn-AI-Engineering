---
id: c02
title: "Deep networks and the shortcut that made them possible"
minutes: 60
---

## In plain words

Think of a long line of editors improving one article. If each editor must rewrite the whole text from memory, mistakes pile up and the article gets worse with every editor. If each editor instead receives the text and only writes small corrections on top of it, a bad editor can simply change nothing. A residual connection is that second rule: each block passes its input along and adds only its corrections. That is why networks with a hundred layers can still learn. The one thing to remember: let each block add a correction instead of starting over.

## Concept

If five layers are good, are fifty better? For a long time the answer was no: beyond a certain depth, networks became worse, even on their own training data. The trick that changed this is almost embarrassingly simple. Let the input of a block skip around it and be added to the output: `output = x + block(x)`. This is a **residual connection**. The block only has to learn what to *change*. Today it is in almost every deep network, including every transformer that you will build in Phase 3.

## Deep dive

**Why plain depth fails.** The signal of the backward pass is multiplied at every layer. In Module 2.1 you saw it vanish. With a residual connection, the gradient of `x + block(x)` with respect to `x` is `1 + (gradient of the block)`. That `1` is an open road: the signal always reaches the first layers, however deep the network is.

**"Do nothing" becomes easy.** An extra layer in a plain network must *learn* to copy its input, which is surprisingly hard. In a residual block it is enough that the weights go to zero. So adding a block rarely makes things worse.

**When the shapes differ.** You can only add tensors of the same shape. If a block halves the size or changes the channels, the shortcut needs a 1x1 convolution with the same stride. A **1x1 convolution** looks at one pixel only and mixes its channels. It is a small linear layer applied everywhere.

**A standard block.** Convolution, batch norm, ReLU, convolution, batch norm, add the shortcut, ReLU. Leave out the bias in the convolutions, because batch norm has its own. A useful detail: start the scale of the last batch norm at zero, so that every block begins by doing nothing.

**A standard network.** A first layer, then stages. Each stage begins by halving the size and doubling the channels. Then global average pooling and a linear layer. ResNet-18, ResNet-50 and most later designs follow this plan.

**Do you have to invent an architecture?** Almost never. Take a known one, and change the first layer for your image size and the last for your classes. Designing networks is a research job. Choosing, training and checking them is yours.

**Small images need care.** ResNets for photos of 224 pixels begin by shrinking the image four times. With a 28 pixel image, only 7 by 7 is left after the first step. Use a gentler start for small images.

**Cost is not only parameters.** A convolution on a large feature map is expensive, although it has few weights, because it is applied at every position. Early layers with large maps often take most of the time. Measure the time and the memory, not just the parameter count.

**And vision transformers?** They cut the image into patches and treat them like words. With a lot of data or good pretrained weights they are excellent. CNNs remain strong on small data and small devices. You will understand the other side after Phase 3.

## Technical example

The same blocks, with and without the shortcut, in networks of 5, 21 and 41 layers. We measure the size of the gradient at the first block before training, and the training loss after 200 steps.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from sklearn.datasets import load_digits
from torch import nn

X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8)[:1300], torch.tensor(y)[:1300]

class Block(nn.Module):
    def __init__(self, width, shortcut):
        super().__init__()
        self.path = nn.Sequential(nn.Conv2d(width, width, 3, padding=1), nn.ReLU(), nn.Conv2d(width, width, 3, padding=1))
        self.shortcut = shortcut

    def forward(self, x):
        out = self.path(x)
        return torch.relu(out + x if self.shortcut else out)

print("layers   shortcut   first gradient   training loss")
for blocks in (2, 10, 20):
    for shortcut in (False, True):
        torch.manual_seed(0)
        net = nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), *[Block(16, shortcut) for _ in range(blocks)],
                            nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(16, 10))
        optimizer = torch.optim.Adam(net.parameters(), lr=0.001)
        for step in range(200):
            i = torch.randint(0, 1300, (64,))
            optimizer.zero_grad()
            nn.functional.cross_entropy(net(X[i]), y[i]).backward()
            if step == 0:
                size = net[1].path[0].weight.grad.abs().mean().item()
            optimizer.step()
        loss = nn.functional.cross_entropy(net(X), y).item()
        print(f"{2 * blocks + 1:>6}   {'yes' if shortcut else 'no':<8}   {size:>14.0e}   {loss:>13.2f}")
```

Running it prints something close to this:

```
layers   shortcut   first gradient   training loss
     5   no                  3e-05            1.21
     5   yes                 3e-04            1.22
    21   no                  1e-11            2.30
    21   yes                 3e-04            0.52
    41   no                  4e-20            2.30
    41   yes                 3e-04            0.31
```

With 5 layers there is no difference. With 41 layers and no shortcut, the gradient has 19 zeros after the decimal point, and the loss stays at `log(10) = 2.30`: pure guessing, after 200 steps. With the shortcut, the gradient has the same size at every depth, and the deepest network has the lowest training loss.

This example leaves out batch norm on purpose, to show the effect of the shortcut alone. Batch norm also helps the signal survive. Real networks use both.

## Real-life scenario

A startup reads damage from drone photos of roofs. An engineer copies a 30-layer network from a blog and types it in again by hand. It trains no better than chance. They spend a week on learning rates. What if they had printed the gradient norm of the first layer? It is `1e-14`. In the typed version, the line `return self.path(x)` is missing its `+ x`. One character group, one week. Their lesson, and yours: use a tested implementation when there is one, and check the first-layer gradient when there is not.

## Common mistakes

- Adding tensors of different shapes, and "fixing" it with broadcasting.
- Forgetting the shortcut in one of many blocks.
- Making a network deeper when the data is the problem.
- Using a first layer made for 224 pixel photos on 28 pixel images.
- Comparing networks by parameters only, and not by time.

## Check yourself

1. Why is the gradient through `x + block(x)` never blocked completely?
2. A block goes from 64 channels at 28x28 to 128 channels at 14x14. What must the shortcut contain?
3. What if you set all weights of all blocks to zero? What does the network compute?
4. A deeper network has a higher *training* loss. Is this overfitting?

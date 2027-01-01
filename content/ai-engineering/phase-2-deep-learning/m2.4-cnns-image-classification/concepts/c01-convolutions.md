---
id: c01
title: "Convolutions: one small detector, used everywhere"
minutes: 60
---

## In plain words

A security guard at a car park looks for broken windows. He does not need a different rule for every parking space: he carries one picture in his head of what a broken window looks like, and checks it against every car. A convolution is that habit. One small pattern is slid over the whole image, and it writes down how well each place matches. The first layers look for simple things like edges, and later layers combine them into wheels, doors and faces. The one thing to remember: one small detector, used in every place.

## Concept

A cat in the left corner and a cat in the right corner are the same cat. The networks you have built so far do not know that. They have separate weights for every pixel, so they must learn the cat again for each place. A **convolution** fixes this. It takes one small filter, for example 3 by 3 weights, slides it over the whole image, and writes down how strongly each place matches. One detector, used everywhere. A **convolutional neural network (CNN)** stacks such layers: the first find edges, the next find corners and textures, and later ones find parts of objects.

## Deep dive

**What one filter computes.** At each position: multiply the patch by the filter, add everything up, add a bias. It is the neuron from Module 2.1, but it looks only at a small window. The result is a **feature map**: a new image that says where the pattern was found.

**Channels.** A colour image has 3 channels. A filter always covers *all* input channels, so its shape is `(3, 3, 3)`. A layer with 32 filters gives 32 feature maps, which are the input channels of the next layer. In PyTorch: `nn.Conv2d(3, 32, kernel_size=3)`.

**Count the weights.** Each filter has `3*3*3 + 1 = 28` numbers, so the layer has `32 * 28 = 896`. A linear layer from a 224 by 224 colour image to only 32 neurons would need 4.8 million. Sharing the weights is what makes images affordable.

**The size of the output.** `(size + 2*padding - kernel) // stride + 1`.

- **Padding** adds zeros around the edge. A 3x3 filter with `padding=1` keeps the size.
- **Stride** is the step of the filter. `stride=2` halves the height and width.
- **Pooling** does the same without weights: `MaxPool2d(2)` keeps the strongest of every four values.

**Receptive field.** How much of the *original image* can one value see? After one 3x3 layer: 3 pixels. After two: 5. After three: 7. That is slow growth. Halving the size makes everything after it grow twice as fast. If the receptive field is smaller than the object, the network must guess from parts.

**The usual shape of a CNN.** Height and width shrink, channels grow: `(3, 224, 224)`, then `(64, 56, 56)`, then `(128, 28, 28)`, and so on. The network gives up *where* and gains *what*. At the end, take the mean over the remaining positions (**global average pooling**) and add one linear layer.

**Is it really independent of position?** Only partly. If the input moves, the feature maps move along with it. That is a property of the convolution itself. Pooling at the end then forgets the place. But strides and edges disturb this, so in practice a CNN is *more robust* to moves, not immune.

**What it does not know.** A CNN is not robust to rotation, to a different size, or to different light, unless it saw such examples. That is the job of augmentation in lesson 3.

**A word about the name.** In mathematics, a convolution flips the filter first. Deep learning libraries do not. Since the weights are learned, it makes no difference.

## Technical example

We train on digits that always stand in the middle of a larger canvas, and test on digits that stand anywhere.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from sklearn.datasets import load_digits
from torch import nn

X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8), torch.tensor(y)

def place(images, corners):                      # put 8x8 digits on an empty 14x14 canvas
    canvas = torch.zeros(len(images), 1, 14, 14)
    for i, (r, c) in enumerate(corners.tolist()):
        canvas[i, :, r:r + 8, c:c + 8] = images[i]
    return canvas

g = torch.Generator().manual_seed(0)
train = place(X[:1300], torch.full((1300, 2), 3))
middle = place(X[1300:], torch.full((497, 2), 3))
anywhere = place(X[1300:], torch.randint(0, 7, (497, 2), generator=g))

def mlp():
    return nn.Sequential(nn.Flatten(), nn.Linear(196, 64), nn.ReLU(), nn.Linear(64, 10))

def cnn():
    return nn.Sequential(
        nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(32, 32, 3, padding=1), nn.ReLU(), nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(32, 10))

print("model   parameters   in the middle   anywhere")
for name, make in (("MLP", mlp), ("CNN", cnn)):
    torch.manual_seed(0)
    model = make()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    for _ in range(15):
        for i in torch.randperm(1300).split(64):
            optimizer.zero_grad()
            nn.functional.cross_entropy(model(train[i]), y[i]).backward()
            optimizer.step()
    score = [(model(t).argmax(1) == y[1300:]).float().mean().item() for t in (middle, anywhere)]
    n = sum(p.numel() for p in model.parameters())
    print(f"{name}     {n:>10,}   {score[0]:>13.2f}   {score[1]:>8.2f}")
```

Running it prints something close to this:

```
model   parameters   in the middle   anywhere
MLP         13,258            0.92       0.13
CNN         14,378            0.94       0.62
```

Both have about the same number of weights and do well on the task they were trained for. When the digits move, the MLP falls almost to guessing, because it learned "ink at pixel 87". The CNN keeps most of its ability, although it never saw a moved digit. It is still far from perfect: strides, pooling and canvas edges all break the ideal.

## Real-life scenario

A factory checks bottles with a camera. The model works in the test and fails after maintenance, because the camera now sits two centimetres further left. What if the model had been a CNN with global pooling? The damage would have been smaller, but not zero. The team changes three things: a CNN, training images that are randomly shifted, and a daily check with five known bottles. The last one is the cheapest, and it is the one that would have raised the alarm on the first morning.

## Common mistakes

- Flattening a large image straight into a linear layer.
- Passing `(H, W, C)` images. PyTorch wants `(C, H, W)`.
- A receptive field smaller than the object.
- Losing small objects by halving the size too early.
- Believing that CNNs do not care about position, rotation or size.

## Check yourself

1. How many parameters has `nn.Conv2d(64, 128, 3)`? And with `bias=False`?
2. An image of 32 pixels passes a 5x5 filter with stride 2 and padding 2. How large is the result?
3. What if you remove global pooling and flatten instead? Which of the two test scores above would change most?
4. Two 3x3 layers see as much as one 5x5 layer. Which has fewer weights, and what else do you gain?

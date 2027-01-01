# Worked examples: CNNs and image classification

The digits and the clothes are real images. The numbers come from the lesson snippets and from my own run of the project.

## Example 1. The camera that moved

Trained on digits in the middle, an MLP fell from 0.92 to 0.13 when the digits stood anywhere. A CNN with a similar number of weights fell from 0.94 to 0.62.

**Scenario.** *What if your camera may move by a few pixels?* Choose the CNN, add random shifts to the training images, and still test with shifted images. The architecture helps, but it does not solve it.

## Example 2. Work out the sizes

```python
def size(n, kernel, stride=1, padding=0):
    return (n + 2 * padding - kernel) // stride + 1

n, field, jump = 28, 1, 1
for name, kernel, stride, padding in (("conv 3", 3, 1, 1), ("conv 3, stride 2", 3, 2, 1), ("conv 3", 3, 1, 1), ("conv 3, stride 2", 3, 2, 1)):
    n = size(n, kernel, stride, padding)
    field, jump = field + (kernel - 1) * jump, jump * stride
    print(f"{name:<17} map {n}x{n}, sees {field} pixels")
```

It prints:

```text
conv 3            map 28x28, sees 3 pixels
conv 3, stride 2  map 14x14, sees 5 pixels
conv 3            map 14x14, sees 9 pixels
conv 3, stride 2  map 7x7, sees 13 pixels
```

**Scenario.** The objects in your photos are 20 pixels wide. *Is this network enough?* No value sees more than 13 pixels before the final average. Add another stage.

## Example 3. Deep and useless, or deep and good

A plain network with 41 layers ended at a loss of 2.30, which is guessing among 10 classes. With shortcuts, the same layers reached 0.31.

**Scenario.** *Your deep network does not learn. What do you print first?* The gradient size of the first layer. Here it was 4e-20 without shortcuts and 3e-04 with them.

## Example 4. Which clothes are mixed up?

My small residual network reached 0.911 on Fashion-MNIST. Recall was 0.983 for bags and 0.747 for shirts. The largest confusion was 104 T-shirts called shirts, and 97 shirts called T-shirts.

**Scenario.** The manager wants "95% overall". *Where is the gain?* Not in bags. Four classes (T-shirt, pullover, coat, shirt) make most of the errors. Better photos of the collar and the buttons would probably help more than a larger network.

## Example 5. When the simple model wins

With 20 photos for each of five new classes: from zero 0.684, frozen features 0.657, fine-tuned 0.712, logistic regression on raw pixels 0.741.

**Scenario.** *What if you had tested only the three networks?* You would have reported fine-tuning as the winner, and missed a better model that trains in a second.

## Example 6. The better score that is worse

A network with a shortcut in its training data scored 0.98 on the normal test set, and 0.82 without the mark. A network trained without the shortcut scored 0.90 and 0.91.

**Scenario.** Two suppliers offer you a model with 98% and one with 90%. *What do you ask for?* A test on your own images, from your own cameras.

## Example 7. A 3 by 3 filter finds an edge

A tiny picture that is dark on the left and bright on the right, and a filter that says "bright to my right, dark to my left". Slide it over every position, with no padding.

```python
import numpy as np


def conv(img, k):
    H, W = img.shape
    out = np.zeros((H - 2, W - 2))
    for i in range(H - 2):
        for j in range(W - 2):
            out[i, j] = np.sum(img[i:i + 3, j:j + 3] * k)   # multiply the patch, add up
    return out


edge = np.array([[-1, 0, 1],
                 [-1, 0, 1],
                 [-1, 0, 1]], dtype=float)       # "bright to my right, dark to my left"
wall = np.array([[0, 0, 0, 9, 9, 9]] * 5, dtype=float)   # dark left half, bright right half
floor = np.array([[0] * 6] * 2 + [[9] * 6] * 3, dtype=float)  # dark top, bright bottom

print(conv(wall, edge).astype(int))
print("strongest at output columns", np.where(conv(wall, edge)[0] == 27)[0].tolist())
print("largest response on the horizontal edge:", float(np.abs(conv(floor, edge)).max()))
```

It prints:

```text
[[ 0 27 27  0]
 [ 0 27 27  0]
 [ 0 27 27  0]]
strongest at output columns [1, 2]
largest response on the horizontal edge: 0.0
```

**Scenario.** The output is large (27) only where the filter sits on the border, and 0 on the flat parts. On a picture whose edge runs the other way, the same filter gives 0 everywhere. A filter is a question, and the output map is where the answer is yes. *What if* the filter's numbers were learned instead of written by hand? That is exactly what the first layer of a CNN does: after training, many of its filters look like this one, at different angles (the 3Blue1Brown video shows this).

## Example 8. Pooling forgives small moves, sometimes

One strong filter response in a 6 by 6 map, max pooled with 2 by 2 squares. Then the object moves right by one pixel, and by two.

```python
import numpy as np


def max_pool(x, size=2):
    H, W = x.shape[0] // size * size, x.shape[1] // size * size
    return x[:H, :W].reshape(H // size, size, W // size, size).max(axis=(1, 3))


x = np.zeros((6, 6))
x[1, 0] = 5.0                                  # one strong response of a filter
moved = np.roll(x, 1, axis=1)                  # the object moves one pixel right
far = np.roll(x, 2, axis=1)                    # ... or two pixels
print(max_pool(x).tolist())
print(max_pool(moved).tolist(), "  after a 1-pixel move")
print(max_pool(far).tolist(), "  after a 2-pixel move")
```

It prints:

```text
[[5.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
[[5.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]   after a 1-pixel move
[[0.0, 5.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]   after a 2-pixel move
```

**Scenario.** A one-pixel move inside the same square changes nothing after pooling. A move across the border of a square changes the pooled map. So pooling gives a little tolerance to position, not full invariance, which is why example 1 still lost accuracy when the digits moved. *What if* your objects can move by 20 pixels? A few poolings will not absorb that. Train with shifted images (exercise E06), and end the network with a global average, which does not care where a feature was found.

## Example 9. A confusion matrix you can read aloud

Synthetic results for 200 test photos of four classes of clothes, where the model often mixes up T-shirts and shirts. Count true class against predicted class.

```python
import numpy as np

names = ["t-shirt", "shirt", "trouser", "bag"]
rng = np.random.default_rng(4)
y = np.repeat(np.arange(4), 50)                       # 50 test photos per class (synthetic)
pred = y.copy()
mix = rng.random(200)
pred[(y == 0) & (mix < 0.22)] = 1                     # t-shirts called shirts
pred[(y == 1) & (mix < 0.30)] = 0                     # shirts called t-shirts
pred[(y == 2) & (mix < 0.04)] = 3

C = np.zeros((4, 4), dtype=int)
for t, p in zip(y.tolist(), pred.tolist()):
    C[t, p] += 1
print("rows = true, columns = predicted")
print(f"{'':>8}" + "".join(f"{n:>9}" for n in names))
for name, row in zip(names, C):
    print(f"{name:>8}" + "".join(f"{v:>9}" for v in row) + f"   recall {row[names.index(name)] / row.sum():.2f}")
print(f"accuracy {np.trace(C) / C.sum():.3f}")
```

It prints:

```text
rows = true, columns = predicted
          t-shirt    shirt  trouser      bag
 t-shirt       43        7        0        0   recall 0.86
   shirt       12       38        0        0   recall 0.76
 trouser        0        0       49        1   recall 0.98
     bag        0        0        0       50   recall 1.00
accuracy 0.900
```

**Scenario.** The accuracy is 0.900, but the table says much more: trousers and bags are almost perfect, and nearly all mistakes sit in the two cells between T-shirt and shirt. Recall per class tells the warehouse which shelf to check by hand. *What if* the test set had 500 bags and 50 shirts? The accuracy would rise without the model changing, because bags are easy. Always report recall per class next to the overall number, and say how many photos each class has.

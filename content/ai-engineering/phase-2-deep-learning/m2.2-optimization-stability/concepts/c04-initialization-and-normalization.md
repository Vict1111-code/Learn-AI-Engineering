---
id: c04
title: "Initialization and normalization: keeping every layer in range"
minutes: 75
---

## In plain words

Picture a message passed by whisper along a line of fifty people. If everyone speaks a little louder than they heard, the last person is shouting. If everyone speaks a little softer, the last person hears nothing. Good starting weights tell each person to speak at the same volume they heard. A normalization layer is like a helper halfway down the line who resets the volume to normal, again and again. The one thing to remember: keep the signal at a steady volume in every layer, and a deep network can learn.

## Concept

A deep network is a long chain of multiplications. If each layer makes the numbers a little larger, they explode after fifty layers. If each makes them a little smaller, they vanish. Two tools keep them in a healthy range. **Initialization** chooses the size of the random starting weights so that the signal starts balanced. **Normalization layers** correct the numbers again and again while the network trains. Together they are a large part of the reason that very deep networks can be trained at all.

## Deep dive

**The size rule.** A neuron adds up `n` inputs. If the weights have a standard deviation of 1, the result is about `sqrt(n)` times larger than the inputs. So divide: a standard deviation of `sqrt(1/n)` keeps the size. ReLU throws away the negative half, so it needs `sqrt(2/n)`. The first is named after Xavier Glorot (whose version also uses the number of outputs), the second after Kaiming He.

**The last layer is special.** Make its weights small. The first predictions are then nearly equal for all classes, and the first loss is close to `log(k)`, as you checked in Module 2.1.

**Batch normalization.** For each *feature*, subtract the mean and divide by the standard deviation **over the current batch**. Then multiply by a learned `gamma` and add a learned `beta`, so the network can undo the scaling where that is useful. It allows larger learning rates and is common in image networks.

**BatchNorm has two modes.** In training it uses the batch. In prediction there may be only one row, so it uses running averages collected during training. In PyTorch you switch with `model.train()` and `model.eval()`. Forgetting `model.eval()` is one of the most common bugs in deep learning: the prediction for one customer then depends on *who else is in the batch*.

**Layer normalization.** For each *row*, subtract the mean and divide by the standard deviation **over its own features**. No other rows are involved, so there is only one mode, the batch size does not matter, and texts of different lengths are no problem. This is why transformers use it. Many recent language models use **RMSNorm**, which skips the mean and only divides by the size.

| | BatchNorm | LayerNorm |
|---|---|---|
| Averages over | the rows of a batch, per feature | the features of one row |
| Training and prediction | different | the same |
| Small batches | noisy, and fails for one row | no effect |
| Typical home | image networks | transformers |

**Where to put it.** In transformers the usual order today is "normalize, then compute, then add the result to the input". It trains more calmly than normalizing at the end. You will build this in Module 3.2.

**Why does it work?** The original explanation, that it stops the inputs of each layer from drifting, has been questioned since. A common view now is that it makes the loss surface smoother. You can use a tool that works while its explanation is still debated. Just do not present the old story as a fact in an interview.

**It does not replace the rest.** Normalization forgives a poor initialization and a wide range of learning rates. It does not repair bad data, a wrong loss, or a missing activation.

## Technical example

First, the size of the signal after 20 ReLU layers with three starting scales. Then the `eval()` bug on one customer.

```python
import numpy as np

rng = np.random.default_rng(0)
print("starting scale        signal after 20 layers    with LayerNorm")
for name, std in (("0.01", 0.01), ("sqrt(2/n)", np.sqrt(2 / 256)), ("0.2", 0.2)):
    sizes = []
    for norm in (False, True):
        a = rng.normal(size=(100, 256))
        for _ in range(20):
            z = a @ rng.normal(0, std, (256, 256))
            if norm:
                z = (z - z.mean(axis=1, keepdims=True)) / np.sqrt(z.var(axis=1, keepdims=True) + 1e-12)
            a = np.maximum(z, 0)
        sizes.append(a.std())
    print(f"{name:<20} {sizes[0]:>22.1e} {sizes[1]:>17.2f}")

def batch_norm(X, mean, var):
    return (X - mean) / np.sqrt(var + 1e-5)

train = rng.normal(50, 10, (10_000, 1))                 # one feature, for example age
mean, var = train.mean(axis=0), train.var(axis=0)       # what the running averages would hold
customer = np.array([[70.0]])
young, old = np.full((7, 1), 25.0), np.full((7, 1), 80.0)
print("prediction mode:      ", batch_norm(customer, mean, var).item().__round__(2))
for name, others in (("young", young), ("old", old)):
    batch = np.vstack([customer, others])
    print(f"training mode, among {name:<6}", batch_norm(batch, batch.mean(axis=0), batch.var(axis=0))[0, 0].round(2))
```

Running it prints:

```text
starting scale        signal after 20 layers    with LayerNorm
0.01                                9.2e-20              0.58
sqrt(2/n)                           4.2e-01              0.61
0.2                                 8.2e+06              0.58
prediction mode:       2.01
training mode, among young  2.65
training mode, among old    -2.65
```

With weights that are too small, nothing is left of the signal after 20 layers. With weights about twice too large, it grows to several million. The right scale keeps it alive, and LayerNorm rescues all three. The second part shows the bug: the same customer of 70 is "rather old", "extremely old" or "extremely young", depending on the neighbours in the batch.

## Real-life scenario

A bank's credit model passes every offline test, where it scores 512 customers at a time. In the app, customers come one by one. What if `model.eval()` is missing in the service? With a batch of one, some frameworks stop with an error, and that is the lucky case. This service collects requests for 50 milliseconds, so batches contain two or three customers, and there is no error at all. A customer is refused at 9:00 and accepted at 9:05 with identical data, because of who else was asking. It takes three weeks to find. The repair is one line, plus a test: *the score of a row must not change when other rows are added to the batch*.

## Common mistakes

- Forgetting `model.eval()` for prediction, or forgetting to switch back with `model.train()`.
- BatchNorm with very small batches.
- One starting scale for all layers, whatever their width.
- Large weights in the last layer, which give a huge first loss.
- Mixing up the axes: features for LayerNorm, rows for BatchNorm.

## Check yourself

1. A layer has 1,000 inputs and ReLU. Which standard deviation do you choose, and what happens with 0.1?
2. Write one test that would have caught the bank's bug.
3. What if you replace BatchNorm with LayerNorm in that model? Is `eval()` still needed?
4. Your batch must shrink from 256 to 4 because of memory. Which normalization worries you, and why?

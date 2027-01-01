---
id: c04
title: "Hunting NaN: where broken numbers are born"
minutes: 60
---

## In plain words

Think of one drop of ink in a bucket of water: soon the whole bucket is grey, and you cannot tell where the drop fell. A `nan` (not a number) in a network is like that drop. One bad calculation, such as zero divided by zero, makes one number `nan`, and every calculation that touches it becomes `nan` too. By the time the loss shows it, the whole network is grey. So you go back, step by step, to find the first bad number. Remember: where you see the `nan` is almost never where it was born.

## Concept

`nan` means "not a number". It is the result of questions without an answer, such as 0 divided by 0. It is also contagious: everything that touches it becomes `nan`, and after one optimizer step *all* weights are gone. So the place where you *see* it is almost never the place where it was *born*. Hunting `nan` means going back to the first broken number. There are only a few birthplaces, and once you know them, you find most of these bugs in minutes.

## Deep dive

**The birthplaces.**

- **Division by zero.** A column with one constant value has a standard deviation of 0. A mask without a single real token gives a mean of 0/0.
- **Logarithm of zero,** or of a negative number. The answer is the stable losses of Module 2.1.
- **Overflow.** `exp(100)` is infinite in `float32`. Infinity minus infinity is `nan`. A softmax written by hand does exactly this.
- **Exploding weights.** Here the numbers grow over many steps. The cure is in Module 2.2.
- **The data.** One empty field in one file.
- **`float16`.** Its largest number is about 65,504. The square of 300 is already infinite, and `1e-8` becomes 0. So a harmless `eps=1e-8` stops protecting you. You will meet this in Module 2.7.

**The gradient can break while the loss is fine.** This is the nasty case. The slope of `sqrt(x)` is `1 / (2 * sqrt(x))`, which is infinite at 0. The value `sqrt(0) = 0` looks innocent. The backward pass does not. The same is true for the length of a zero vector if you write it yourself, and for `x ** 0.5`.

**The `where` trap.** You protect yourself: `torch.where(x > 0, x.sqrt(), 0)`. The result is right. The gradient is `nan`, because PyTorch also goes backward through the branch that was *not* chosen, and 0 times infinity is `nan`. The solution is to make the *input* safe before the dangerous function: `torch.where(x > 0, x, 1).sqrt()`, and then choose.

**The search.**

1. **When?** Log the loss and the gradient norm per step. Find the first bad step. Was the norm climbing before (explosion), or did it come from nowhere (a birthplace)?
2. **Which batch?** Keep the row numbers. Run this one batch alone. If it fails again, look at the rows.
3. **Forward or backward?** Is the loss of this step already broken? If the loss is finite and the gradients are not, look for `sqrt`, a norm, a division, or `where`.
4. **Which layer?** Hooks on every layer report the first output that is not finite. You write this in E04. For the backward pass, `torch.autograd.set_detect_anomaly(True)` names the operation and shows the line. It is slow, so switch it on only for the search.

**Repair the cause.** Replacing `nan` by 0 with `nan_to_num`, or skipping bad batches in silence, moves the problem to a place where nobody will find it. If you must skip a step, count it and raise an alarm when it happens often.

**Fail early.** One line in the training loop, `if not math.isfinite(loss.item()): raise ...` with the step and the row numbers, saves you a night of training on dead weights. Never save a checkpoint before this check, or you overwrite the last good one.

## Technical example

Three suspects. For each, the value and the gradient, once naive and once safe.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch

def show(name, f, x):
    x = torch.tensor(x, requires_grad=True)
    value = f(x)
    value.sum().backward()
    print(f"{name:<24} value {[round(v, 2) for v in value.flatten().tolist()]}   gradient {[round(v, 2) for v in x.grad.tolist()]}")

show("sqrt with where", lambda x: torch.where(x > 0, x.sqrt(), 0.0), [4.0, 0.0])
show("safe input, then sqrt", lambda x: torch.where(x > 0, torch.where(x > 0, x, 1.0).sqrt(), 0.0), [4.0, 0.0])
show("length of zeros", lambda v: (v ** 2).sum().sqrt(), [0.0, 0.0])
show("length with eps inside", lambda v: ((v ** 2).sum() + 1e-12).sqrt(), [0.0, 0.0])
show("softmax by hand", lambda z: z.exp() / z.exp().sum(), [100.0, 0.0])
show("torch.softmax", lambda z: z.softmax(dim=0), [100.0, 0.0])

half = torch.tensor([300.0, 1e-8], dtype=torch.float16)
print("float16: 300 squared is", (half[0] ** 2).item(), "and 1e-8 is", half[1].item())

torch.autograd.set_detect_anomaly(True)
x = torch.tensor([4.0, 0.0], requires_grad=True)
try:
    torch.where(x > 0, x.sqrt(), 0.0).sum().backward()
except RuntimeError as e:
    print("anomaly mode:", str(e).split(".")[0])
torch.autograd.set_detect_anomaly(False)
```

Running it prints:

```text
sqrt with where          value [2.0, 0.0]   gradient [0.25, nan]
safe input, then sqrt    value [2.0, 0.0]   gradient [0.25, 0.0]
length of zeros          value [0.0]   gradient [nan, nan]
length with eps inside   value [0.0]   gradient [0.0, 0.0]
softmax by hand          value [nan, 0.0]   gradient [nan, nan]
torch.softmax            value [1.0, 0.0]   gradient [0.0, 0.0]
float16: 300 squared is inf and 1e-8 is 0.0
anomaly mode: Function 'SqrtBackward0' returned nan values in its 0th output
```

Compare lines 1 and 2: the same values, but the first poisons the gradient. Lines 3 and 4 show why libraries add a tiny number *inside* the root. In line 5 a perfectly ordinary score of 100 breaks a softmax written by hand. And the last line shows that PyTorch can name the guilty operation, if you ask.

## Real-life scenario

A team trains a model for similar product photos. After 9 hours: `nan`. They restart with a lower learning rate, and after 14 hours: `nan`. What if they had saved the batch numbers? Both times it is the same photo: completely black. Its feature vector is zero, the length of a zero vector is 0, and they divide by the length. The learning rate had only changed *when* the photo came up. The repair is an `eps` in the division. The better repair is a data check that would have removed 212 black photos. The lost time is 23 hours, and the missing line was `log(batch_ids)`.

## Common mistakes

- Lowering the learning rate as the answer to every `nan`.
- Adding `eps` outside the root instead of inside.
- Replacing `nan` by 0 and moving on.
- Leaving anomaly detection on for the whole training.
- Saving a checkpoint full of `nan` over the last good one.

## Check yourself

1. The loss is 0.42 and finite, and in the next step it is `nan`. What broke, and in which pass?
2. Why does `where(x > 0, log(x), 0)` not protect the gradient?
3. What if you compute the mean over a mask that is empty? Give two safe versions, and say what each one means.
4. Which `eps` would you choose for `float16`, and why not `1e-8`?

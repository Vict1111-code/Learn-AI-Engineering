---
id: c02
title: "Many heads, and a machine that copies"
minutes: 60
---

## In plain words

A newspaper does not send one reporter to a big football match. One watches the ball, one watches the coach, and one talks to the fans. At the end, the editor puts their notes side by side into one story. The heads of attention are those reporters: each one looks at the same sentence for something different, and a last step joins what they found. Remember this: more heads means more ways of looking at the same words at the same time, not more words.

## Concept

One attention layer gives each token one mixture. But a word may need several things at the same time: the word before it, its subject, and the place where it appeared last. So the vector is cut into parts, and each part has its own small attention with its own queries, keys and values. These are the **heads**. At the end, their answers are put side by side again and mixed by one more matrix.

## Deep dive

**The cost stays the same.** With `d = 512` and 8 heads, each head works with 64 numbers. Eight small tables cost about as much as one large one, and the number of parameters does not depend on the number of heads: `4 × d²` for the four matrices.

**The shapes** are the hardest part of the code. From `(b, t, d)`:

- three linear layers: again `(b, t, d)`, three times
- cut: `(b, t, heads, d/heads)`, then swap two axes: `(b, heads, t, d/heads)`
- scores: `(b, heads, t, t)`
- answers: `(b, heads, t, d/heads)`
- swap back and join: `(b, t, d)`, then the last matrix

**The swap is not optional.** A `reshape` straight to `(b, heads, t, d/heads)` gives the right shape and the wrong content. The example below shows what happens.

**What do heads do?** Nobody tells them. They specialize during training because it helps. One famous team of two heads is easy to find, and I trained it for you.

**A machine that copies.** The task: a random sequence of 5 to 20 symbols, and then the same sequence again. Predict the second part. Nothing can be learned by heart, since every sequence is new. In a text, this is what happens with names: after "Chinedu Okafor" once, the next "Chinedu" is followed by "Okafor".

With **one** layer, the model reached 1%, and more training did not help. With **two** layers it reached 100% after about 150 to 200 steps, a few seconds on a CPU. Look at where the heads look:

- **Layer 1:** 47 to 76% of the weight goes to the token *directly before*. So each token learns who stood in front of it.
- **Layer 2:** 93 to 97% goes to the token *that followed the same symbol last time*. The query says "I am an X, who had an X in front of him?", and the answer is the next symbol.

Neither layer can do this alone. The second uses what the first has written into the vector. Such pairs are called **induction heads**. They have been found in large language models too, and they are one reason why a model can pick up a pattern from your prompt.

**Fewer keys and values.** When a model writes text, the keys and values of all earlier tokens are kept in memory (Module 3.6). To save memory, many models let several heads share one set of keys and values. This is called *grouped-query attention*. The queries stay separate.

**How many heads?** Usually so that each has 32 to 128 numbers. In my copying task, one head worked as well as four. With an easy task you do not see the difference, so do not draw large conclusions from small ones.

## Technical example

The shapes at every step, and the silent bug.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch

torch.manual_seed(0)
b, t, d, heads = 2, 6, 12, 3
qkv, out = torch.nn.Linear(d, 3 * d, bias=False), torch.nn.Linear(d, d, bias=False)

def run(x, split, show=False):
    note = lambda name, a: print(f"{name:<18} {tuple(a.shape)}") if show else None
    note("x", x)
    q, k, v = qkv(x).chunk(3, dim=-1);                     note("q, k, v", q)
    q, k, v = split(q), split(k), split(v);                note("split into heads", q)
    scores = q @ k.transpose(-1, -2) / q.shape[-1] ** 0.5; note("scores", scores)
    scores = scores.masked_fill(torch.ones(t, t, dtype=torch.bool).triu(1), float("-inf"))
    y = scores.softmax(-1) @ v;                            note("each head's answer", y)
    y = y.transpose(1, 2).reshape(b, t, d);                note("merged", y)
    y = out(y);                                            note("output", y)
    return y

right = lambda a: a.view(b, t, heads, d // heads).transpose(1, 2)
wrong = lambda a: a.reshape(b, heads, t, d // heads)       # the same shape, but the tokens are mixed

x = torch.randn(b, t, d)
run(x, right, show=True)
changed = x.clone()
changed[:, -1] += 1                                        # only the last token is different
for name, split in (("right", right), ("wrong", wrong)):
    moved = (run(x, split) - run(changed, split)).abs().amax(dim=(0, 2)) > 1e-6
    print(name, "- tokens whose output changed:", moved.nonzero().flatten().tolist())
```

Running it prints:

```text
x                  (2, 6, 12)
q, k, v            (2, 6, 12)
split into heads   (2, 3, 6, 4)
scores             (2, 3, 6, 6)
each head's answer (2, 3, 6, 4)
merged             (2, 6, 12)
output             (2, 6, 12)
right - tokens whose output changed: [5]
wrong - tokens whose output changed: [3, 4, 5]
```

Only the last token was changed, so only the last output may change. With the wrong split, the outputs of tokens 3 and 4 change as well: they saw the future, although the mask is there and every shape is right. In training, such a model looks wonderful.

## Real-life scenario

A startup in Lagos fine-tunes a model for customer chats. The name of the customer appears in the first line, and the model must repeat it correctly in the last one, also when it is a rare name that is cut into five tokens. What if the chat is so long that the first line no longer fits into the context? Then there is nothing to copy from, and the model invents a name that sounds plausible. No amount of training repairs this. The solution is to repeat the important facts in the system message, close to the end. Whoever knows how copying works, knows where to put the facts.

## Common mistakes

- `reshape` without `transpose`.
- Calling `view` after `transpose` without `reshape` or `contiguous`. This one at least complains.
- Dividing by the root of `d` instead of the root of `d/heads`.
- Forgetting the last matrix, so that the heads are never mixed.
- Drawing conclusions about large models from one tiny task.

## Check yourself

1. How many parameters has an attention layer with `d = 768` and 12 heads, without bias? And with 24 heads?
2. Why does copying need two layers? Say in one sentence what the first writes and what the second reads.
3. Which test finds the wrong split at once?
4. What if the same symbol appeared twice in the first part, each time followed by a different one? What would the second head do?

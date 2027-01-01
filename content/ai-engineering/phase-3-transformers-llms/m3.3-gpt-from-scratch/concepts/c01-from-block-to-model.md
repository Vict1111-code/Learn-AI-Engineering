---
id: c01
title: From a block to a model
minutes: 60
---

## In plain words

Building a GPT is like building a storey house once you can build one floor. At the bottom is a door where each word becomes a row of numbers. Above it, the same floor is built again and again. At the top is a window that looks at the whole list of words and gives each one a score: how likely is it to come next? Remember this: a GPT is a door, a stack of equal floors, and a window, and nothing more.

## Concept

You have the block. A GPT is surprisingly little more: a table that turns each token into a vector, a stack of blocks, one last normalization, and an output that gives every token of the vocabulary a score. That is all. The model that writes your emails has the same plan, only larger.

"GPT" stands for *generative pretrained transformer*. "Decoder-only" means: only the part that writes. Every token looks back, and none looks ahead.

## Deep dive

**The path of a token.** Token number 1,734 → row 1,734 of the table, a vector with `d` numbers → through all blocks → normalization → a score for each of the 4,096 possible next tokens → softmax → probabilities.

**One table, used twice.** The input table has a row for each token. The output layer compares the final vector with a row for each token. These are similar jobs, so many models use the *same* table for both. This is called **weight tying**. For my model with `d = 192` and 4 blocks, it saves 786,432 of 3.3 million parameters. Larger models often use two separate tables, because there the table is only a small part.

**Starting values matter.** Every weight starts at random, with a spread of 0.02. The last matrix of each worker gets an even smaller spread, divided by the root of `2 × layers`. The reason: all workers add to the same stream. With 24 additions of full size, the stream would grow with every layer.

**The first loss is a free test.** A model that knows nothing should give every token the same chance. Then the loss is `log(4096) = 8.32`. Mine started at 8.35. What if the starting values are ten times larger? The first loss was 12.13. This model is not ignorant, but *sure and wrong*. After 100 steps, its validation loss was 6.16, and that of the good start 5.32.

**The context has an end.** The model is trained with windows of a fixed length, 128 tokens in my case. Longer texts must be cut. With learned positions, a longer text crashes. With rotary positions it runs, but as you saw in Module 3.2, it does not run well.

**What the model does not have.** No memory between two calls, no list of facts, no plan for the sentence. There is one thing it can do: give a probability to every possible next token.

## Technical example

The first loss for three spreads, and the number of parameters by calculation. To keep it short, there are no blocks here: the token goes from the table directly to the output.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import math
import torch
import torch.nn.functional as F

V, d = 4096, 192
torch.manual_seed(0)
tokens, targets = torch.randint(V, (2, 5000))
print(f"guessing: log({V}) = {math.log(V):.2f}")
for spread in (0.02, 0.2, 1.0):
    table = torch.randn(V, d) * spread                       # used twice: at the input and at the output
    x = table[tokens]
    x = x / x.pow(2).mean(-1, keepdim=True).sqrt()           # the last normalization
    print(f"spread {spread:<4} first loss {F.cross_entropy(x @ table.T, targets):7.2f}")

layers, hidden = 4, 512
blocks = layers * (4 * d * d + 3 * d * hidden + 2 * d)
print(f"parameters: table {V * d:,} + blocks {blocks:,} + last norm {d} = {V * d + blocks + d:,}")
```

Running it prints:

```text
guessing: log(4096) = 8.32
spread 0.02 first loss    8.36
spread 0.2  first loss   38.32
spread 1.0  first loss  192.13
parameters: table 786,432 + blocks 1,771,008 + last norm 192 = 2,557,632
```

Why is it so bad here with large values? The same table is used twice, so each token fits best to *itself*. Without blocks in between, the model claims with great certainty that every word is followed by the same word again. In the full model, the blocks mix everything, and the damage is smaller, but you can still see it.

## Real-life scenario

A student trains a GPT on Hausa news. The first loss is 11.9, with a vocabulary of 8,000 tokens. The training runs for a night. The loss falls to 6 and stays there. What if she had calculated for one minute? `log(8000)` is 9.0. A first loss of 11.9 says that something was wrong before the first step. The starting values had a spread of 0.2 instead of 0.02, a typing mistake. One character repaired it.

## Common mistakes

- Creating the tied table, and then overwriting one of the two by another initialization.
- Forgetting the last normalization.
- Counting the tied table twice.
- Applying softmax in the model *and* again inside the loss.
- Not looking at the first loss.

## Check yourself

1. What should the first loss be with a vocabulary of 50,000?
2. Why may the last matrices of the workers even start at 0? What does the model calculate then?
3. What if you doubled the context from 128 to 256 with rotary positions: how many parameters are added?
4. How many times does each token pass through the table during one forward pass?

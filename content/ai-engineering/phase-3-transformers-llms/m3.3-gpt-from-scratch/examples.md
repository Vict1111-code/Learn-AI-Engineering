# Worked examples: Build GPT from scratch

## Example 1. Is this first loss all right?

| Vocabulary | First loss | Verdict |
|---|---|---|
| 4,096 | 8.35 | fine, `log(4096)` is 8.32 |
| 4,096 | 12.1 | starting values too large |
| 65 | 4.2 | fine, `log(65)` is 4.17 |
| 4,096 | 2.0 | impossible for an untrained model: look for a leak |

**Scenario.** *What if the first loss is right, but does not fall?* Then look at the learning rate, at the optimizer (does it know the parameters?) and at the gradients.

## Example 2. Who is better?

Model A: loss 1.45 per letter. Model B: loss 3.51 per token, with 3.494 characters per token.

```python
import math

print(f"A: {1.45 / math.log(2):.2f} bits per character")
print(f"B: {3.51 / 3.494 / math.log(2):.2f} bits per character")
```

It prints:

```text
A: 2.09 bits per character
B: 1.45 bits per character
```

**Scenario.** *What if they were measured on different texts?* Then even bits per character say little. Some texts are simply easier to predict than others.

## Example 3. How long will it take?

One step takes 0.56 seconds. 2,000 steps are about 19 minutes. **Scenario.** *What if you double `d`?* The blocks have four times as many parameters, so count on up to four times as long. Measure 20 steps before you plan the night.

## Example 4. Four curves

| Training | Validation | What now? |
|---|---|---|
| falls | falls | keep going |
| falls | rises | more text, smaller model, dropout, or stop here |
| flat at `log(vocab)` | the same | bug: optimizer, learning rate or gradient |
| almost 0 | almost 0 | bug: `y` is not moved, or the mask is missing |

## Example 5. What does the sample tell you?

> The city of Lagosa , which is the first of the city 's largest city in the city of the city .

**Scenario.** Your manager says: "It is broken." *What do you answer?* The grammar of short pieces is right, so the model has learned something. The circles come from always choosing the most probable token. The missing facts come from the size and the small amount of text. These are three different things, with three different solutions.

## Example 6. The text is its own teacher

Ten tokens, windows of four. The answers `y` are the same tokens, moved by one place.

```python
import numpy as np

text = np.arange(10) * 10 + 7            # ten token numbers: 7, 17, 27, ...
context = 4
x = np.stack([text[i:i + context] for i in (0, 4)])
y = np.stack([text[i + 1:i + 1 + context] for i in (0, 4)])
print("x:", x.tolist())
print("y:", y.tolist())
print("questions per window:", context)
```

It prints:

```text
x: [[7, 17, 27, 37], [47, 57, 67, 77]]
y: [[17, 27, 37, 47], [57, 67, 77, 87]]
questions per window: 4
```

**Scenario.** One window of 4 tokens holds 4 training questions: after `7` comes `17`, after `7 17` comes `27`, and so on. Nobody labelled anything. *What if* `y` were not moved, so that `y` equals `x`? The model would only have to copy its input, the loss would fall to almost 0 in a few steps, and it would learn nothing. That is the last row of the table in Example 4.

## Example 7. One sentence, three temperatures

After "the best", the model gives four candidates a score. The temperature divides the scores before the softmax.

```python
import numpy as np

words = ["quality", "price", "rice", "of"]
scores = np.array([2.0, 1.5, 0.5, -1.0])          # the model's scores after "the best"
for t in (0.5, 1.0, 2.0):
    p = np.exp(scores / t - (scores / t).max())
    p /= p.sum()
    print(f"T={t}: " + "  ".join(f"{w} {q:.2f}" for w, q in zip(words, p)))
```

It prints:

```text
T=0.5: quality 0.70  price 0.26  rice 0.04  of 0.00
T=1.0: quality 0.53  price 0.32  rice 0.12  of 0.03
T=2.0: quality 0.40  price 0.31  rice 0.19  of 0.09
```

**Scenario.** At 0.5, "quality" wins most of the time, and the shop descriptions all sound the same. At 2.0, even "of" gets 9%, and some sentences break. *What if* you set the temperature to 0? Then the best token always wins, and you get the circles of Example 5. E08 builds this dial and two more.

## Example 8. The learning rate over one run

Warm-up for 100 steps, then half a cosine wave down to a tenth of the top, as in lesson 3 and E03.

```python
import math


def learning_rate(step, steps, top, warmup, low=0.1):
    if step < warmup:
        return top * (step + 1) / warmup
    if step >= steps:
        return low * top
    done = (step - warmup) / (steps - warmup)
    return low * top + (top - low * top) * 0.5 * (1 + math.cos(math.pi * done))


for step in (0, 49, 99, 100, 550, 1000, 1200):
    print(f"step {step:>4}: {learning_rate(step, 1000, 3e-3, 100):.6f}")
```

It prints:

```text
step    0: 0.000030
step   49: 0.001500
step   99: 0.003000
step  100: 0.003000
step  550: 0.001650
step 1000: 0.000300
step 1200: 0.000300
```

**Scenario.** The rate climbs from almost nothing to 0.003, because large steps on random weights push the model somewhere bad. Halfway through the fall, at step 550, it is 0.00165, and after the end it stays at 0.0003. *What if* you stop the run at step 600 to save time? The rate is still high there, and the last steps, which usually bring a good part of the gain, never happen. Plan the schedule for the steps you will really run.

## Example 9. The first loss tells you about the start

An untrained model with small starting scores should be about as unsure as a fair draw among 4,096 tokens. With large starting values, it is sure, and wrong.

```python
import numpy as np

rng = np.random.default_rng(0)
vocab, tokens = 4096, 512
targets = rng.integers(0, vocab, size=tokens)
for spread in (0.02, 2.0):
    logits = rng.normal(0, spread, size=(tokens, vocab))
    logits -= logits.max(axis=1, keepdims=True)
    logp = logits - np.log(np.exp(logits).sum(axis=1, keepdims=True))
    loss = -logp[np.arange(tokens), targets].mean()
    print(f"spread {spread}: first loss {loss:.2f}, log(vocab) {np.log(vocab):.2f}, perplexity {np.exp(loss):,.0f}")
```

It prints:

```text
spread 0.02: first loss 8.32, log(vocab) 8.32, perplexity 4,093
spread 2.0: first loss 10.26, log(vocab) 8.32, perplexity 28,697
```

**Scenario.** With a spread of 0.02, the first loss is `log(4096)`, and the perplexity says "as unsure as a choice among about 4,096 tokens". With a spread of 2, the loss is two nats higher. This is the "starting values too large" row of Example 1, made with your own numbers. *What if* the first loss were 2.0? No untrained model can be that good. Look for a leak, as in Example 1.

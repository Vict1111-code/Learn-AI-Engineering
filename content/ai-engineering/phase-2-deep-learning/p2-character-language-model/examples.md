# Example: a results section from another project

This shows how a small results section can look. The case is **invented** (a model that predicts the next bus stop), and all its numbers are made up, so that you can see the form without copying the content.

## The results

> **Question.** Does a network predict the next stop of a bus better than simple counting, and if so, because of what?
>
> **Answer.** Yes, but by less than we expected. On unseen weeks the network has a loss of 0.91 (three seeds, 0.90 to 0.92), and counting the last two stops has 0.97. Most of the gain comes from the time of day, and almost nothing from the size of the network.
>
> | Model | Loss on unseen weeks |
> |---|---|
> | Knows nothing (40 stops) | 3.69 |
> | The most frequent stops | 2.80 |
> | Counting, last two stops | 0.97 |
> | Network, mean of 3 seeds | 0.91 |
>
> | One piece removed | I expected | Measured |
> |---|---|---|
> | No time of day | +0.02 | **+0.05** |
> | Half the width | +0.05 | +0.00 |
> | One stop back instead of eight | +0.20 | +0.04 |
>
> **What I learned.** Two of my three predictions were wrong. I believed that a long history matters. In fact, the last two stops and the clock say almost everything.
>
> **What it cannot do.** It has never seen a road closure. On the two days with a closure, it was worse than counting.
>
> **Not tested.** Other cities, weekends, and training for longer than one hour.

**Why it works.** The answer comes first. The simple method is in the same table as the network. The predictions are shown next to the measurements, also the wrong ones. The spread between seeds is there, so the reader can judge whether 0.06 is a real difference. And it says where the model fails.

## What a sample section can look like

> Prompt, temperature and seed were chosen before I looked. These are the first outputs, not the best ones.
>
> - **Temperature 0.5:** the same three routes again and again, all of them possible
> - **Temperature 1.0:** possible routes with sometimes a strange detour
> - **Temperature 1.5:** stops from two different ends of the city, one after the other
>
> The form is right long before the meaning is: the model learned early that a route begins at a terminus, and never learned that a bus does not turn around in the middle of a bridge.

## What if your transformer does not beat counting?

Then report it, and find out why. Was it trained long enough? Can it memorize one batch? Does it use the positions? A report that explains a failure with evidence passes. A report that hides it does not.

# Runnable examples: the pieces of the project, in NumPy

The four examples below run in the page. They use tiny texts instead of Shakespeare, so that you can see every number. Your project does the same things with PyTorch and 1.1 million characters.

## Example 1. A bigram model is a table of counts

The first of your three models. Count which character follows which, add one to every count so that nothing is impossible, and turn each row into probabilities.

```python
import math

import numpy as np

text = "the cat sat on the mat. the rat ate the yam. the cat ran."
chars = sorted(set(text))
ix = {c: i for i, c in enumerate(chars)}
V = len(chars)

counts = np.ones((V, V))                               # add-one: no pair ever has probability 0
for a, b in zip(text, text[1:]):
    counts[ix[a], ix[b]] += 1
P = counts / counts.sum(axis=1, keepdims=True)         # each row: what follows this letter

def loss(s):
    return -np.mean([math.log(P[ix[a], ix[b]]) for a, b in zip(s, s[1:])])

print(f"{V} characters; knowing nothing costs log({V}) = {math.log(V):.2f}")
print(f"bigram loss on its own text:  {loss(text):.2f}")
print(f"bigram loss on 'the rat sat.': {loss('the rat sat.'):.2f}")
row = P[ix["h"]]
print(f"after 'h': 'e' with {row[ix['e']]:.2f}, each other character with {row.min():.2f}")
```

It prints:

```text
13 characters; knowing nothing costs log(13) = 2.56
bigram loss on its own text:  1.65
bigram loss on 'the rat sat.': 1.64
after 'h': 'e' with 0.33, each other character with 0.06
```

The loss falls from 2.56 (guessing among 13 characters) to about 1.65. The new sentence "the rat sat." costs about the same as the training text, because every pair in it was seen. After "h", the table has learned one thing: "e". That is all a bigram can know, one character back.

**Scenario.** Your transformer reaches a test loss of 2.49, and you are pleased. *What if* you had not trained the bigram first? You would not know that 2.50 costs one second of counting, and that your transformer has learned almost nothing beyond it. The guide's hint says exactly this: a transformer that stops near 2.5 probably does not use its attention.

## Example 2. Sampling with a temperature and a seed

`sample.py` must print the same text for the same seed, and the temperature must change how adventurous it is. Here is the whole idea with a bigram table.

```python
import numpy as np

text = "banana bandana ban nab anna"
chars = sorted(set(text))
ix = {c: i for i, c in enumerate(chars)}
counts = np.full((len(chars), len(chars)), 0.1)        # a little smoothing
for a, b in zip(text, text[1:]):
    counts[ix[a], ix[b]] += 1
P = counts / counts.sum(axis=1, keepdims=True)

def sample(start, n, temperature, seed):
    rng = np.random.default_rng(seed)                  # the seed makes the sample repeatable
    out = [start]
    for _ in range(n):
        p = P[ix[out[-1]]]
        if temperature == 0:
            k = int(np.argmax(p))                      # always the most likely next character
        else:
            q = p ** (1 / temperature)                 # the same as dividing the logits by the temperature
            k = int(rng.choice(len(chars), p=q / q.sum()))
        out.append(chars[k])
    return "".join(out)

for t in (0, 0.5, 1.0, 3.0):
    print(f"temperature {t}: {sample('b', 24, t, seed=1)!r}")
print("same seed, same text:", sample("b", 24, 1.0, seed=7) == sample("b", 24, 1.0, seed=7))
```

It prints:

```text
temperature 0: 'banananananananananananan'
temperature 0.5: 'banananana banananananann'
temperature 1.0: 'bananandan dababa b anann'
temperature 3.0: 'ban nabdad dbanab b anabn'
same seed, same text: True
```

At temperature 0 the model always takes the most likely character and falls into a loop ("nananana"). At 0.5 it is still repetitive, at 1.0 it follows its real probabilities, and at 3.0 it takes rare pairs far too often. With the same seed, the same text comes out: that is what makes your `samples.md` repeatable.

**Scenario.** Someone shows you one beautiful sample and says the model is good. *What if* they tried 30 seeds and showed the best? The guide asks for the *first* outputs, with prompt, temperature and seed chosen in advance. A fixed seed makes that honest promise checkable.

## Example 3. The causal mask, and the test that proves it

Self-attention lets each position look at the others. In a language model it must never look at later ones. The mask sets those scores to minus infinity, so their weight becomes exactly 0.

```python
import numpy as np

def causal_attention(x):
    T = len(x)
    scores = x @ x.T / np.sqrt(x.shape[1])             # how much each position looks at each other one
    scores[np.triu(np.ones((T, T), dtype=bool), k=1)] = -np.inf   # no looking into the future
    w = np.exp(scores - scores.max(axis=1, keepdims=True))
    w = w / w.sum(axis=1, keepdims=True)
    return w, w @ x

rng = np.random.default_rng(0)
x = rng.normal(size=(5, 4))                            # 5 positions, 4 numbers each
w, out = causal_attention(x)
print(np.round(w, 2))

x2 = x.copy()
x2[4] = 100.0                                          # change only the last position
_, out2 = causal_attention(x2)
print("positions 0-3 unchanged:", np.allclose(out[:4], out2[:4]), "| position 4 changed:", not np.allclose(out[4], out2[4]))
```

It prints:

```text
[[1.   0.   0.   0.   0.  ]
 [0.25 0.75 0.   0.   0.  ]
 [0.17 0.13 0.7  0.   0.  ]
 [0.01 0.01 0.08 0.9  0.  ]
 [0.15 0.29 0.16 0.13 0.28]]
positions 0-3 unchanged: True | position 4 changed: True
```

Every row of weights sums to 1 and has zeros above the diagonal: position 2 looks only at positions 0, 1 and 2. Changing the last input changes only the last output. This is the test that your project must pass for all three models: "changing later characters never changes earlier outputs".

**Scenario.** Your transformer reaches a loss of 0.05 after 300 steps and writes "MO:MO:MO:". *What if* you forgot the mask? Each position can read the answer it is asked to predict, the loss collapses, and the samples are nonsense. The brief shows this exact failure. This test catches it before any training.

## Example 4. Is the model copying?

A low loss and a sample that looks like Shakespeare could mean the model has memorized lines. The copy check asks: how many windows of the sample appear word for word in the training text?

```python
train = "to be or not to be that is the question whether tis nobler in the mind to suffer"
samples = {
    "copied": "that is the question whether",
    "new": "to suffer the mind is noble",
}

def copied_share(sample, text, n=12):
    windows = [sample[i:i + n] for i in range(len(sample) - n + 1)]
    return sum(w in text for w in windows) / len(windows)

def longest_copy(sample, text):
    best = ""
    for i in range(len(sample)):
        for j in range(i + len(best) + 1, len(sample) + 1):
            if sample[i:j] in text:
                best = sample[i:j]
            else:
                break
    return best

for name, s in samples.items():
    print(f"{name:7} 12-character windows found in training: {copied_share(s, train):.0%}, longest copy {longest_copy(s, train)!r}")
```

It prints:

```text
copied  12-character windows found in training: 100%, longest copy 'that is the question whether'
new     12-character windows found in training: 0%, longest copy ' the mind '
```

The first sample is a piece of the training text: every 12-character window is found. The second one reuses words and short phrases (" the mind " is 10 characters), which every language model does, but no window of 12 characters is copied. Your `samples.md` reports this number for 3,000 characters of your own samples.

**Scenario.** A model trained for too long on a small text reaches a very low training loss. *What if* its samples are mostly copies? Then the test loss is probably rising, and the samples prove memorizing, not writing. Report the share of copied windows next to the test loss, and the two together tell the story.

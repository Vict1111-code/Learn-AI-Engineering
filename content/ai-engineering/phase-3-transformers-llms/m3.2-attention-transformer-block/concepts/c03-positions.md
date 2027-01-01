---
id: c03
title: "Positions: who stands where"
minutes: 60
---

## In plain words

Pour the words of a sentence into a bag and shake it. "Ada pays Musa" and "Musa pays Ada" give the same bag, yet they mean very different things for Ada's wallet. Attention on its own only sees the bag. So each word gets a stamp that says where it stands, like a seat number on a ticket. Today's models often turn each word's numbers a little further for each step along the sentence, so that the distance between two words shows in how far apart they are turned. Remember this: without positions, the model cannot tell word order at all.

## Concept

Attention compares contents. It does not know *where* a token is. Without help, "Ada pays Musa" and "Musa pays Ada" give each word exactly the same result. So the position has to be put into the numbers. There are three common ways: a learned vector for each position, a fixed pattern of waves, and turning the vectors by an angle.

## Deep dive

**Learned positions.** A second embedding table: row 0 for the first place, row 1 for the second, and so on. Added to the token vector. Simple, and good. But there is a fixed largest length, and a row that never appeared in training contains only noise.

**Waves.** The original Transformer adds fixed sine and cosine values with different speeds. The first numbers change quickly from place to place, the last ones slowly, like the seconds, minutes and hours of a clock. Nothing to learn, and no largest length.

**Rotary positions (RoPE).** Most open models of today use this one. Nothing is added. Instead, inside each attention layer, the queries and keys are **turned**: two numbers at a time form a point, and this point is turned by an angle that grows with the position. Each pair has its own speed.

Why does this help? The dot product of two turned vectors depends only on the *difference* of their angles, so on the **distance** between the two tokens. Token 3 looks at token 0 in the same way as token 503 looks at token 500. What was learned at the beginning of a text also works in the middle. The lengths of the vectors do not change, and the values are not turned at all: only *where to look* depends on the position, not *what is handed over*.

**What I measured.** The copying task from lesson 2, two layers, trained with sequences of up to 20 symbols, three runs each:

| Positions | 20 symbols | 40 symbols, never seen in training |
|---|---|---|
| rotary | 100% | 40 to 55% |
| learned | 100% | 45 to 46% |
| none | 49 to 51% | 26 to 28% |

Two surprises. First, **without positions it still reaches 50%**. The causal mask gives away a little: the first token sees one token, the tenth sees ten. Second, **rotary did not save the model at double length**. The rule "only the distance counts" is built in, but the model still met distances it had never practised. "Works for any length" is true for the formula, not for the model. If you need long texts, train with long texts.

**A larger base for longer texts.** The slowest pair has to turn less than a full circle over the whole text, otherwise two different distances look alike to it. This is why models for long contexts often use a base far above the classic 10,000, and why some methods for longer contexts change the angles afterwards and train a little more.

**When you generate text** token by token, the new token does not have position 0. Its position must go on counting. A model that repeats itself strangely after the first new token often has this bug. This is what the parameter `start` in E03 is for.

## Technical example

Two sentences with the same words, and one pair of vectors at different places.

```python
import numpy as np

rng = np.random.default_rng(0)
vec = {w: rng.normal(size=8) for w in ("Ada", "pays", "Musa")}
Wq, Wk, Wv = rng.normal(size=(3, 8, 8)) / 3

def rotate(x):
    a = np.arange(len(x))[:, None] / 10000 ** (np.arange(0, 8, 2) / 8)
    out = np.empty_like(x)
    out[:, 0::2] = x[:, 0::2] * np.cos(a) - x[:, 1::2] * np.sin(a)
    out[:, 1::2] = x[:, 0::2] * np.sin(a) + x[:, 1::2] * np.cos(a)
    return out

def attention(sentence, rotary):
    x = np.stack([vec[w] for w in sentence.split()])
    q, k, v = x @ Wq, x @ Wk, x @ Wv
    if rotary:
        q, k = rotate(q), rotate(k)
    s = q @ k.T / np.sqrt(8)
    w = np.exp(s) / np.exp(s).sum(-1, keepdims=True)
    return dict(zip(sentence.split(), w @ v))

for rotary in (False, True):
    a, b = attention("Ada pays Musa", rotary), attention("Musa pays Ada", rotary)
    print("rotary " if rotary else "without", {w: round(float(abs(a[w] - b[w]).max()), 3) for w in a})

q, k = rng.normal(size=(2, 8))
def score(i, j):
    x = np.zeros((max(i, j) + 1, 8)); y = x.copy(); x[i] = q; y[j] = k
    return round(float(rotate(x)[i] @ rotate(y)[j]), 4)
print("distance 3:", score(3, 0), score(10, 7), score(503, 500), " distance 5:", score(5, 0))
```

Running it prints:

```text
without {'Ada': 0.0, 'pays': 0.0, 'Musa': 0.0}
rotary  {'Ada': 0.044, 'pays': 0.177, 'Musa': 0.116}
distance 3: 0.0602 0.0602 0.0602  distance 5: -1.0414
```

Without positions, the difference between the two sentences is exactly 0 for every word: the model cannot know who pays. With rotary, each word gets a different result. The last line shows the main property. The same pair at distance 3 gives the same score at the beginning, in the middle and far into a text. At distance 5 it gives another one.

## Real-life scenario

A law firm lets a model search contracts for the notice period. Contracts of 10 pages work well. With 80 pages, the model finds less and less in the last third, although everything fits into the context. What if they had asked for the *lengths in training* instead of the largest possible length? The model allowed 32,000 tokens, but was mostly trained on short texts. They cut the contracts into overlapping parts of 8 pages, ask for each one, and combine the answers. Test a model at the length at which you will use it.

## Common mistakes

- No positions at all. The loss still falls, as you have seen, so nobody notices.
- Starting again at 0 for every generated token.
- Turning the values as well.
- Two versions of the pairs. Some programs turn neighbours `(0, 1)`, others `(0, d/2)`. Weights trained with one do not work with the other.
- Believing the number on the package: the largest context is not the length at which the model is good.

## Check yourself

1. Why does the length of a vector not change when it is turned?
2. What if you turned only the queries, but not the keys?
3. A model has learned positions for 1,024 tokens. What happens with token 1,025?
4. Why can a model without positions still solve half of the copying task?

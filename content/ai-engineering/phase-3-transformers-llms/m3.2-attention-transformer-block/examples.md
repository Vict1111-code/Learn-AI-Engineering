# Worked examples: Attention and the transformer block

## Example 1. One row by hand

A query meets three keys with the scores 2, 1 and 1. With `e² = 7.39` and `e¹ = 2.72`, the shares are `7.39 / 12.83 = 0.58`, `0.21` and `0.21`. The values 10, 20 and 30 give `0.58 × 10 + 0.21 × 20 + 0.21 × 30 = 16.3`.

**Scenario.** *What if the first score becomes minus infinity through a mask?* Its share is 0. The other two get 0.5 each, and the result is 25.

## Example 2. The two meanings of True

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
import torch.nn.functional as F

x = torch.tensor([[[1.0, 0.0], [0.0, 1.0], [5.0, 5.0]]])
allowed = torch.ones(3, 3, dtype=torch.bool).tril()
y = F.scaled_dot_product_attention(x, x, x, attn_mask=allowed)
print("first token:", y[0, 0].tolist())
y = F.scaled_dot_product_attention(x, x, x, is_causal=True)
print("first token:", y[0, 0].tolist())
```

It prints:

```text
first token: [1.0, 0.0]
first token: [1.0, 0.0]
```

**Scenario.** The first token of a causal model can only see itself, so it must get its own value back. *What if it does not?* Then your mask is the wrong way round. This is the fastest check there is.

## Example 3. Which part is broken?

| What you see | Look here first |
|---|---|
| Training loss near 0 after a few steps | the mask, or the split into heads |
| Learns, but mixes up who did what | positions |
| Two blocks learn, twelve do not | residual, normalization, starting values |
| Good in training, nonsense when writing | positions that start again at 0 |

## Example 4. Parameters in your head

`d = 1024` and 24 blocks: `12 × 1024² ≈ 12.6 million` per block, together about 300 million.

**Scenario.** *What if you double `d`?* Four times as many. *And if you double the number of blocks?* Only twice as many.

## Example 5. Copying and the context

A chat contains the order number at the top. The model should repeat it at the end.

**Scenario.** *Why does it work for a number it has never seen?* It does not know the number. It looks for the place where the same beginning stood, and takes what came next. *When does it fail?* When the first line has dropped out of the context, or when two similar numbers appear in the text.

## Example 6. Three tokens with a causal mask, in NumPy

Example 1 did one row by hand. Here the computer does all three rows, with a mask that lets each token look only at itself and back. To keep it small, the queries, keys and values are the token vectors themselves.

```python
import numpy as np

x = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])       # three tokens, d = 2; here q = k = v = x
scores = x @ x.T / np.sqrt(2)
allowed = np.tril(np.ones((3, 3), dtype=bool))             # each token looks at itself and back
scores = np.where(allowed, scores, -np.inf)
w = np.exp(scores - scores.max(axis=1, keepdims=True))
w = w / w.sum(axis=1, keepdims=True)
print(w.round(2))
print((w @ x).round(2))
```

It prints:

```text
[[1.   0.   0.  ]
 [0.33 0.67 0.  ]
 [0.25 0.25 0.5 ]]
[[1.   0.  ]
 [0.33 0.67]
 [0.75 0.75]]
```

**Scenario.** Read the weights row by row. The first token sees only itself, so its row is `1 0 0`. The last token fits itself best (its score is the largest), so it takes half of its own value. Every row adds up to 1. *What if* a row of weights has numbers above the diagonal? Then a token looked into the future, and the mask is wrong. This picture is worth printing once for every new attention code.

## Example 7. Why divide by the square root of d

Scores are sums of `d` products. The larger `d`, the wider they spread, and the softmax becomes a hard choice.

```python
import numpy as np

rng = np.random.default_rng(0)
for d in (4, 64, 512):
    q, K = rng.standard_normal(d), rng.standard_normal((8, d))
    for label, s in (("raw   ", K @ q), ("scaled", K @ q / np.sqrt(d))):
        w = np.exp(s - s.max())
        w /= w.sum()
        print(f"d={d:<3} {label} largest weight {w.max():.2f}")
```

It prints:

```text
d=4   raw    largest weight 0.30
d=4   scaled largest weight 0.20
d=64  raw    largest weight 1.00
d=64  scaled largest weight 0.46
d=512 raw    largest weight 0.95
d=512 scaled largest weight 0.28
```

**Scenario.** At `d = 64` without scaling, one key takes all the weight, and the gradient of the others is almost zero. Divided by `sqrt(d)`, the spread stays about the same for every `d`, and the row stays soft. The exact numbers depend on the random draw; the pattern does not. *What if* you use `d` instead of `sqrt(d)`? Now the scores become too small for large `d`, and every row tends to a plain average. E05 measures both.

## Example 8. "Ada pays Musa" or "Musa pays Ada"?

Attention without positions gives "Ada" exactly the same output in both sentences. Add a position to each token and the outputs differ.

```python
import numpy as np

rng = np.random.default_rng(1)
d = 4
table = {"Ada": rng.standard_normal(d), "pays": rng.standard_normal(d), "Musa": rng.standard_normal(d)}


def attend(words, positions=None):
    x = np.array([table[w] for w in words])
    if positions is not None:
        x = x + positions[: len(words)]
    s = x @ x.T / np.sqrt(d)
    w = np.exp(s - s.max(axis=1, keepdims=True))
    return (w / w.sum(axis=1, keepdims=True)) @ x


a, b = attend(["Ada", "pays", "Musa"]), attend(["Musa", "pays", "Ada"])
print("same word, same output, no positions:", np.allclose(a[0], b[2]))
p = np.array([[np.sin(t), np.cos(t), np.sin(t / 100), np.cos(t / 100)] for t in range(3)])
a, b = attend(["Ada", "pays", "Musa"], p), attend(["Musa", "pays", "Ada"], p)
print("same word, same output, with positions:", np.allclose(a[0], b[2]))
```

It prints:

```text
same word, same output, no positions: True
same word, same output, with positions: False
```

**Scenario.** A payments assistant that cannot tell these two apart will send money the wrong way. *What if* you only add positions at the very first layer? That is what the original transformer did, and it works, because the position is then part of the stream that every later layer reads. E06 proves the same with a test.

## Example 9. Rotary positions only see the distance

Turn the query and the key by their positions, as in E03. The score depends on how far apart they are, not on where they stand.

```python
import numpy as np


def turn(v, position, base=10000):
    out = v.copy()
    for i in range(0, len(v), 2):
        angle = position / base ** (i / len(v))
        c, s = np.cos(angle), np.sin(angle)
        out[i], out[i + 1] = v[i] * c - v[i + 1] * s, v[i] * s + v[i + 1] * c
    return out


q, k = np.array([1.0, 2.0, 0.5, -1.0]), np.array([0.5, -1.0, 2.0, 1.0])
for qp, kp in ((5, 3), (105, 103), (5, 0)):
    print(f"query at {qp:>3}, key at {kp:>3}: score {turn(q, qp) @ turn(k, kp):.4f}")
```

It prints:

```text
query at   5, key at   3: score -1.1444
query at 105, key at 103: score -1.1444
query at   5, key at   0: score 1.6173
```

**Scenario.** The first two lines have the same distance, 2, and the same score, although one pair stands 100 places further on. The third pair is 5 apart and gets another score. *What if* your text is a paragraph in the middle of a long contract? Its words still relate to each other in the same way as at the start. That is one reason why most open models use rotary positions.

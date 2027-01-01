---
id: c01
title: "Attention: queries, keys and values"
minutes: 70
---

## In plain words

Picture a busy bus park. Each driver shouts where the bus is going, and each passenger listens for the place they need. A passenger walks mostly to the driver whose shout fits the trip, a little to the others, and not at all to the ones that do not fit. Attention works the same way: every word asks a question, every word offers a label, and each word collects information mostly from the words whose label fits its question. The shares always add up to one whole. Remember this: attention is a weighted average, where the fit between question and label decides the weights.

## Concept

The word "bank" means something else beside "river" than beside "loan". Your embeddings from Module 2.5 give it one vector for all cases. **Attention** repairs this: every token looks at the other tokens, decides which of them matter, and takes information from them.

It works like a search. Each token sends out a **query**: what am I looking for? Each token also offers a **key**: what can I be found by? And a **value**: what do I hand over? Where query and key fit well, much of the value flows. The result is a mixture of the values, with weights that add up to 1.

## Deep dive

**In one line:** `softmax(Q Kᵀ / √d) V`. Read it from the inside out:

1. `Q Kᵀ`: every query times every key. For `t` tokens this is a table of `t × t` scores. A dot product is large if two vectors point in the same direction.
2. `/ √d`: keep the scores at a sensible size.
3. `softmax` over each **row**: the scores become shares that add up to 1.
4. `V`: mix the values with these shares.

**Where do Q, K and V come from?** From the same token vector, through three learned matrices. This is why it is called *self*-attention. The three jobs need three different vectors: "bank" is looking for water, but it offers "place". If the queries come from one text and the keys and values from another, it is *cross*-attention, as in translation.

**Why divide by √d?** A dot product adds up `d` products. With random numbers, its spread grows with √d. With `d = 1024` the scores are spread over about 32 instead of 1. Softmax then gives almost everything to one token, and its slope becomes almost zero. In my measurement with ten keys and `d = 1024`, the gradient that comes back through softmax was about eight times smaller without the division. The network would learn slowly at the start, just when it has the most to learn.

**The causal mask.** A language model predicts the next token. During training it sees the whole text at once, so it could simply look at the answer. The mask forbids this: a token may look at itself and at what came before. Forbidden scores become minus infinity **before** the softmax. Then their share is exactly 0, and the others still add up to 1.

**Compare it with the LSTM** of Module 2.5. There, a word had to pass through every step in between, and was forgotten on the way. Here, every token reaches every earlier one in a single step. All tokens are calculated at the same time, which is what a GPU does best.

**The price: a table of t × t.** Twice the text means four times the scores. For 8,000 tokens it is 64 million scores per head and layer. Fast versions never store the whole table, but the work remains.

**Weights are not an explanation.** It is tempting to read them as "the model thinks this word is important". They only show where one head took its information in one layer. Be careful with this in reports.

## Technical example

First, attention with keys made by hand, so that you can follow every number. Then the reason for the square root.

```python
import numpy as np

words = ["the", "bank", "of", "the", "river", "was", "wet"]
# Made by hand for this example. Columns: money, water
keys   = np.array([[0, 0], [0, 0], [0, 0], [0, 0], [0, 4], [0, 0], [0, 2]], float)
values = np.array([[0, 0], [.5, .5], [0, 0], [0, 0], [0, 1], [0, 0], [0, 1]], float)
query  = np.array([[3, 3]], float)                    # "bank" asks: is there money or water around me?

def attention(q, k, v, mask=None):
    scores = q @ k.T / np.sqrt(k.shape[-1])
    if mask is not None:
        scores = np.where(mask, scores, -np.inf)
    w = np.exp(scores - scores.max(-1, keepdims=True))
    w /= w.sum(-1, keepdims=True)
    return w @ v, w

out, w = attention(query, keys, values)
print("free:  ", {f"{i}:{a}": round(float(b), 2) for i, (a, b) in enumerate(zip(words, w[0]))}, "->", out[0].round(2))
mask = np.arange(7)[None] <= 1                           # "bank" is word 1, so it may see words 0 and 1
out, w = attention(query, keys, values, mask)
print("causal:", {f"{i}:{a}": round(float(b), 2) for i, (a, b) in enumerate(zip(words, w[0]))}, "->", out[0].round(2))

rng = np.random.default_rng(0)
for d in (4, 64, 1024):
    q, k = rng.normal(size=(2000, 1, d)), rng.normal(size=(2000, 10, d))
    raw = (q @ k.swapaxes(1, 2))[:, 0]
    top = lambda s: (np.exp(s - s.max(-1, keepdims=True)) / np.exp(s - s.max(-1, keepdims=True)).sum(-1, keepdims=True)).max(-1).mean()
    print(f"d = {d:>4}: scores spread {raw.std():5.1f}, largest weight {top(raw):.2f}, after dividing by sqrt(d) {top(raw / np.sqrt(d)):.2f}")
```

Running it prints:

```text
free:   {'0:the': 0.0, '1:bank': 0.0, '2:of': 0.0, '3:the': 0.0, '4:river': 0.98, '5:was': 0.0, '6:wet': 0.01} -> [0. 1.]
causal: {'0:the': 0.5, '1:bank': 0.5, '2:of': 0.0, '3:the': 0.0, '4:river': 0.0, '5:was': 0.0, '6:wet': 0.0} -> [0.25 0.25]
d =    4: scores spread   2.0, largest weight 0.50, after dividing by sqrt(d) 0.30
d =   64: scores spread   7.9, largest weight 0.87, after dividing by sqrt(d) 0.32
d = 1024: scores spread  31.9, largest weight 0.96, after dividing by sqrt(d) 0.32
```

In the free version, "bank" finds "river" and becomes water. In the causal one it cannot see "river", since that word comes later. Its two possible keys are equal, so it takes the average, and stays undecided. A language model lives with this: the meaning of "bank" becomes clear only at the later tokens, which can look back at both.

The last lines show the square root at work. Without it, one key takes almost everything, more and more with a larger `d`. With it, the picture stays the same for every size.

## Real-life scenario

A team builds a model that predicts the next purchase of a customer. In training, 97% of the answers are right. In use, 11%. They look for overfitting for a week. What if they had changed the *last* purchase of a customer, and looked at whether the predictions for the *earlier* ones changed? They did change: somebody had passed the mask with `True` meaning "forbidden" to a function in which `True` means "allowed". The model had copied the answers. This test takes five lines, and you write it in E02. In PyTorch itself both meanings exist: `nn.MultiheadAttention` reads `True` as forbidden, and `scaled_dot_product_attention` as allowed.

## Common mistakes

- Softmax over the wrong axis. Each **row** must add up to 1.
- Setting forbidden weights to 0 after the softmax.
- Mixing up the two meanings of a boolean mask.
- Dividing by `d` instead of its root, or by the full `d` when there are several heads.
- Reading weights as reasons.

## Check yourself

1. Write down the shapes of Q, K, V, the scores and the output for 7 tokens and `d = 32`.
2. What does a token receive if all its scores are equal?
3. Why does the first token of a text always give itself the weight 1 in a causal model?
4. What if you use the same matrix for queries and keys? Which relations between two words can then no longer be different in the two directions?

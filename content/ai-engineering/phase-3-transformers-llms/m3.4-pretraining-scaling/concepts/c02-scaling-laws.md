---
id: c02
title: "Scaling laws: predicting the result before you pay"
minutes: 70
---

## In plain words

A farmer who tries small amounts of fertiliser on a few test plots can draw a curve of harvest against fertiliser, and predict the big field before buying a whole lorry load. Language models behave in a similarly regular way: as the model and its data grow, the error falls along a smooth curve. Teams train a few cheap small models, draw the curve, and read off what the big one will reach. The curve flattens at some point, because no amount of money removes every error. Remember this: small runs can predict big runs, if you fit the right curve.

## Concept

Larger models with more data have lower loss. That alone is no surprise. The surprise is *how regular* it is. Over many powers of ten, the loss falls along a smooth curve, a **power law**. If you know the curve, you can train a few small models cheaply and predict the large one before you pay for it. This is how teams plan runs that cost millions.

## Deep dive

**A power law** looks like `loss = A · n^(-alpha)`. In a chart with logarithmic axes it is a straight line. Each time you multiply the size by ten, the loss falls by the same factor.

**But the loss cannot reach zero.** Text contains real surprise: nobody can predict the name in the next sentence of a news story. So the useful form has an offset: `loss = E + A · n^(-alpha)`. `E` is the floor that this curve approaches.

**The well-known form** from the Chinchilla paper has both size `N` and tokens `D`:

`loss = E + A / N^alpha + B / D^beta`

Three parts: what nobody can learn, what is missing because the model is too small, and what is missing because it has read too little.

**My five runs.** Five models like yours, from 156,000 to 2.6 million parameters, all on the same 1.2 million tokens:

| Parameters | Validation loss |
|---|---|
| 156,320 | 5.242 |
| 362,816 | 4.820 |
| 725,664 | 4.592 |
| 1,315,968 | 4.519 |
| 2,557,632 | 4.426 |

The fitted offset is about 4.31. That is **not** the floor of English. It is the floor of 1.2 million tokens: with so little text, even an infinitely large model cannot do much better. The curve says what it was asked about, and nothing more.

**And with more data?** The model with 725,664 parameters, with its own learning rate schedule for each length:

| Tokens | Validation loss |
|---|---|
| 307,200 | 5.532 |
| 614,400 | 5.065 |
| 1,228,800 | 4.592 |
| 2,457,600 | 4.202 |

Doubling the data brought about 0.4 to 0.47 each time. A model 3.5 times larger, with the same data, brought 0.17. At this size, data is the bottleneck, by far. You could not have guessed this without measuring.

**One schedule per run.** To measure the loss after fewer tokens, train a separate run that is that long, with its schedule ending there. A point in the middle of a long run has a learning rate that is still high, and is too pessimistic. The Chinchilla authors give this as one reason why an earlier study recommended models that were too large for their data.

**Is the curve to be trusted?** The honest test: fit with the four smallest runs, and predict the fifth. You will see that the choice of the form matters more than the precision of the fit.

**What does a scaling law not tell you?** The loss, not the skills. Some abilities seem to appear suddenly at a certain size. Often this is because the test counts only fully correct answers, while the loss improves smoothly. Measure what you need.

## Technical example

Fit both forms with four of the runs, and predict the fifth.

```python
import numpy as np

# Five of my runs: the same 1,228,800 tokens, models of different size (all parameters counted).
n = np.array([156_320, 362_816, 725_664, 1_315_968, 2_557_632], dtype=float)
loss = np.array([5.2416, 4.8197, 4.5923, 4.5191, 4.4256])

def fit_offset(n, loss):
    best = None
    for E in np.linspace(0, loss.min() * 0.9999, 3000):
        slope, intercept = np.polyfit(np.log(n), np.log(loss - E), 1)
        error = ((E + np.exp(intercept) * n ** slope - loss) ** 2).sum()
        if best is None or error < best[0]:
            best = (error, E, np.exp(intercept), -slope)
    return best[1:]

def fit_pure(n, loss):
    slope, intercept = np.polyfit(np.log(n), np.log(loss), 1)
    return np.exp(intercept), -slope

E, A, alpha = fit_offset(n[:4], loss[:4])
A2, alpha2 = fit_pure(n[:4], loss[:4])
print(f"fitted on the four smallest: offset law E = {E:.2f}, alpha = {alpha:.2f};  pure law alpha = {alpha2:.3f}")
print(f"prediction for the largest:  offset law {E + A * n[4] ** -alpha:.3f}, pure law {A2 * n[4] ** -alpha2:.3f}, measured {loss[4]:.3f}")
E, A, alpha = fit_offset(n, loss)
for size in (2.6e6, 26e6, 260e6):
    print(f"offset law, all five runs, {size / 1e6:>5.1f} million parameters: {E + A * size ** -alpha:.3f}")
```

Running it prints:

```text
fitted on the four smallest: offset law E = 4.35, alpha = 0.80;  pure law alpha = 0.071
prediction for the largest:  offset law 4.445, pure law 4.252, measured 4.426
offset law, all five runs,   2.6 million parameters: 4.427
offset law, all five runs,  26.0 million parameters: 4.332
offset law, all five runs, 260.0 million parameters: 4.314
```

The pure power law predicts 4.25 for the largest model. The real value is 4.43. That is a mistake of 0.17, almost as large as the whole progress between the last two models. The law with an offset predicts 4.45, 0.02 too pessimistic. And look at the last lines: with these 1.2 million tokens, a hundred times more parameters would bring almost nothing. More data would.

## Real-life scenario

A startup has a budget for one run of a model with 3 billion parameters. They train models of 20, 50, 100 and 200 million parameters, and draw a straight line. It predicts a loss that would beat a known open model. They tell their investors. What if they had held back the 200 million model and predicted it from the other three? The line would have missed it, too optimistically. They would have seen that their data, 40 billion tokens, could not carry a model of 3 billion. They train 1 billion on the same data instead, and reach the predicted value.

## Common mistakes

- Fitting a straight line where the curve bends.
- Reading points from the middle of a long run instead of separate runs.
- Mixing up the floor of the data with the floor of the language.
- Counting parameters differently in different runs, with and without the token table.
- Predicting a hundred times beyond the largest run.

## Check yourself

1. Why is the floor `E` of my five runs not the true entropy of English?
2. What does `alpha = 0.34` mean, in words, for ten times more parameters?
3. What if you fitted the law to runs with *different* tokenizers?
4. Why is predicting a held-back run a better test than a good fit on all of them?

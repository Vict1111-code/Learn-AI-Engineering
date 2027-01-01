---
id: c02
title: "Sampling: temperature, top-k and top-p"
minutes: 50
---

## In plain words

The model does not give one next word. It gives a list of words with a chance for each, like a menu with stars next to every dish. Greedy always orders the dish with the most stars, so the meal is the same every day. Sampling rolls a die that follows the stars, so the meal varies. Temperature makes the die fairer or more loyal to the favourite, and top-k and top-p simply tear the least-liked dishes off the menu first. Remember: the model gives chances, and the sampler decides how adventurous the choice is.

## Concept

The model gives a probability to every token. Which one you take is not decided by the model, but by the **sampler**. The same model writes the same sentence again and again with one setting, and nonsense with another. Three settings appear in almost every API: temperature, top-k and top-p.

## Deep dive

**Greedy** takes the most probable token. It is repeatable, and good for short, exact answers. For longer text it goes in circles, as you saw in Module 3.3.

**Temperature** divides the scores before the softmax. Below 1, the likely tokens become even more likely. Above 1, the distribution becomes flatter. It changes *how* the probabilities are spread, never their order.

**Top-k** keeps the `k` most likely tokens and draws among them. Simple, but blind to the situation: after "The capital of Nigeria is", the model is almost sure, and 39 of the 40 kept tokens are nonsense. After "My favourite food is", 40 may be too few.

**Top-p** (nucleus sampling) keeps the smallest set of tokens that together have at least the probability `p`. When the model is sure, that is one token. When it is unsure, it can be hundreds. The paper that introduced it argued that both maximizing the probability and drawing from the whole distribution lead to bad text: the first to repetition, the second to the many unlikely tokens in the long tail. Top-p cuts off that tail.

**The order.** First the temperature, then top-k, then top-p. With another order, the same numbers mean something else.

**What I measured.** Your GPT from Module 3.3, 300 prompts from the validation text, 48 new tokens each, one seed:

| Setting | Repeated 4-token pieces | Tokens the model gave less than 1% | Mean log-probability |
|---|---|---|---|
| greedy | 39.1% | 0% | −1.48 |
| temperature 0.7 | 3.4% | 17.1% | −2.49 |
| temperature 1.0 | 0.1% | 36.9% | −3.77 |
| temperature 1.3 | 0.0% | 57.3% | −5.38 |
| temperature 1.0, top-k 40 | 0.9% | 20.0% | −2.70 |
| temperature 1.0, top-p 0.9 | 0.3% | 31.9% | −3.29 |
| temperature 0.8, top-p 0.95 | 1.8% | 20.5% | −2.67 |

Greedy repeats more than a third of its pieces: " , the <unk> of the <unk> of the <unk>". Pure sampling at temperature 1 picks a token from the unlikely tail more than a third of the time, and at 1.3, more than half: "abonsie substantial order was indicating the demolity". The settings in between trade one problem against the other. No row is "correct": they are choices.

**Which to choose?** For facts, code and anything that must be checked: greedy or a low temperature. For writing that should not sound repetitive: a moderate temperature with top-p. And always a fixed seed when you compare settings, otherwise you compare luck.

**Beyond sampling.** A *repetition penalty* lowers the scores of tokens that appeared recently. *Stop sequences* end the answer at a given text. Both are in most APIs.

## Technical example

What top-k and top-p keep when the model is sure and when it is unsure, and what the temperature does to four probabilities.

```python
import numpy as np

def keep_top_p(probs, p):
    order = np.argsort(-probs)
    before = np.cumsum(probs[order]) - probs[order]
    return int((before < p).sum())

def describe(name, probs):
    h = -(probs * np.log(probs)).sum()
    print(f"{name:<8} entropy {h:4.2f}  top-k 40 keeps 40,  top-p 0.9 keeps {keep_top_p(probs, 0.9):>3}")

vocab = 1000
sure = np.r_[0.95, np.full(vocab - 1, 0.05 / (vocab - 1))]       # "The capital of Nigeria is" ...
unsure = np.exp(-np.arange(vocab) / 150.0); unsure /= unsure.sum()   # "My favourite food is" ...
describe("sure", sure)
describe("unsure", unsure)

scores = np.log(np.array([0.6, 0.25, 0.1, 0.05]))
for t in (0.5, 1.0, 1.5):
    p = np.exp(scores / t); p /= p.sum()
    print(f"temperature {t}: {np.round(p, 3)}")
```

Running it prints:

```text
sure     entropy 0.54  top-k 40 keeps 40,  top-p 0.9 keeps   1
unsure   entropy 6.00  top-k 40 keeps 40,  top-p 0.9 keeps 344
temperature 0.5: [0.828 0.144 0.023 0.006]
temperature 1.0: [0.6  0.25 0.1  0.05]
temperature 1.5: [0.487 0.272 0.148 0.093]
```

Top-k keeps 40 in both cases. Top-p keeps 1 when the model is sure and 344 when it is not. And a temperature of 0.5 turns 60% into 83%, without changing the order.

## Real-life scenario

A company uses a model to write product descriptions at temperature 1.2, "for creativity". Customers find words that do not exist, and once a wrong price. What if they had measured, as above, how often the sampler picks tokens that the model itself finds very unlikely? At 1.2, it is a large share. They switch to temperature 0.8 with top-p 0.9 for descriptions, and to greedy for every field with facts such as prices and sizes, which they take from their database anyway.

## Common mistakes

- Using temperature 1 without top-p for long text.
- Using sampling for answers that must be exact.
- Comparing settings without a fixed seed.
- Applying top-p before the temperature.
- Thinking a lower temperature makes the model know more. It only makes it more sure of what it already thinks.

## Check yourself

1. What happens to the probabilities when the temperature approaches 0?
2. Why can top-p keep one token at one step and 300 at the next?
3. What if you set top-k to 1? Which sampler is that?
4. Which setting would you use for an assistant that fills in a tax form, and why?

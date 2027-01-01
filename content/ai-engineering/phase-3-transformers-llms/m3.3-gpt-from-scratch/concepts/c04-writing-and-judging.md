---
id: c04
title: Writing text, and judging it honestly
minutes: 50
---

## In plain words

Writing with a model is like a game where a friend tells a story one word at a time. After each word, the friend looks at the list of possible next words and picks one. If the friend always picks the safest word, the story goes in circles. If the friend picks wildly, it turns into nonsense. The temperature is the dial between the two. Remember this: the same model can write dull, lively or silly text, depending only on how you choose the next word.

## Concept

The model gives probabilities for one token. To write a text, you choose one, put it at the end, and ask again. A text of 200 tokens is 200 questions. How you choose decides whether the text is dull, lively or nonsense. The model stays the same.

## Deep dive

**Always the most probable one** (temperature 0). Sounds sensible, and gives this from my model:

> The city of Lagosa , which is the first of the city 's largest city in the city of the city . The city is a `<unk>` of the city 's population , which is the largest city of the city 's largest city in the city of the city .

It goes in circles. Each repetition makes the next one more probable. Heads for copying, like those of Module 3.2, probably play a part in this.

**Drawing with temperature 0.8:**

> The school was founded in the stetration of the Hastings Parks , but they were still hard singing for a " chorus in the slopes " and " expressed on the `<unk>` of [ the poem ] as well . "

**With temperature 1.2:**

> The city of Lagosa and attended the city of Lord Park ; threatened shortse after the autopsans ; China saw campaign , in the slrop makes minute portal expeditional arms .

These are the first outputs, with seeds chosen in advance. I did not pick the best ones.

**What has the model learned?** Look closely. Commas and quotation marks are in the right places. Brackets are closed. "was founded in the", "but they were": the grammar holds for a few words. New words look English: "stetration". But there is no meaning beyond half a sentence. The model does not know Lagos. It even invented a word, "Lagosa", since the name is rare in the text, and an "a" after "Lagos" seemed a good continuation to it.

This is the honest state of a model with 2.6 million parameters that has read 11 megabytes for 19 minutes. A large model has the same plan, thousands of times more parameters, and a million times more text.

**The `<unk>`** comes from the data: the makers of WikiText-2 replaced rare words by it, and put spaces around punctuation. The model imitates this faithfully. You get what you feed.

**The end of the text.** A model does not stop by itself. Real models learn a special token that says "finished". Without it, you decide when to stop.

**Judge with more than your feelings.** Three things belong into every report:

1. **The loss** on text it has never seen, next to a counting baseline.
2. **Samples** with prompts and seeds chosen before you look. The *first* ones.
3. **A test for copying.** Does a longer piece of the output appear word for word in the training text? Then the model is quoting, not writing.

**It is slow, and wastefully so.** For each new token, my code calculates the whole window again, although only one token was added. For my tiny model that is 4 to 6 thousandths of a second. For a large one it would be unusable. The repair is called *KV cache*, and you build it in Module 3.6.

## Technical example

What does the temperature do to four candidates? And what does this mean for a whole text?

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch

words = [" city", " town", " river", " banana"]
scores = torch.tensor([3.0, 2.0, 1.0, -2.0])
for t in (0.2, 0.8, 1.0, 1.5):
    p = (scores / t).softmax(-1)
    print(f"temperature {t}:", {w: round(v, 3) for w, v in zip(words, p.tolist())})

# How likely is a text of 100 tokens without a single "banana"?
for t in (0.8, 1.0, 1.5):
    p = (scores / t).softmax(-1)[3].item()
    print(f"temperature {t}: {(1 - p) ** 100:.0%} of texts stay clean")
```

Running it prints:

```text
temperature 0.2: {' city': 0.993, ' town': 0.007, ' river': 0.0, ' banana': 0.0}
temperature 0.8: {' city': 0.73, ' town': 0.209, ' river': 0.06, ' banana': 0.001}
temperature 1.0: {' city': 0.662, ' town': 0.244, ' river': 0.09, ' banana': 0.004}
temperature 1.5: {' city': 0.552, ' town': 0.283, ' river': 0.145, ' banana': 0.02}
temperature 0.8: 87% of texts stay clean
temperature 1.0: 64% of texts stay clean
temperature 1.5: 14% of texts stay clean
```

The second part is the important one. " banana" has a chance of 0.4% at temperature 1. That sounds like nothing. But over 100 tokens, every third text contains such a slip. One wrong word is then part of the text, and the model continues from there as if it were true. This is why many methods cut off the improbable tokens completely (Module 3.6).

## Real-life scenario

A founder shows investors a demo of her own model for school texts in Igbo. The sample is beautiful. An investor asks: "Is this the first output?" It was the best of 40. The second one, live, is nonsense. What if she had shown the first three outputs, the loss next to a counting model, and one sentence on what the model cannot do yet? The investors know that a small model is not perfect. What they were testing was whether they could believe her numbers.

## Common mistakes

- Choosing the best sample and not saying so.
- Forgetting to cut the text to the context. It crashes, or quietly becomes worse.
- Leaving the model in training mode with dropout.
- Testing only with temperature 0 and believing the model is broken.
- Expecting facts from a tiny model.

## Check yourself

1. Why does the text at temperature 0 end up in circles?
2. What happens to the probabilities when the temperature becomes very large?
3. How would you test in ten lines whether an output of 200 characters was copied?
4. What if your training text contained the sentence "All rights reserved." ten thousand times? Where would you see it?

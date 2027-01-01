---
id: c02
title: "Data, windows and a loss that can be compared"
minutes: 60
---

## In plain words

A teacher covers the next word of a story with one hand and asks the class to guess it. Then the hand moves one word on, and the teacher asks again. The story itself holds every right answer, so nobody has to mark anything by hand. To compare two classes fairly, the teacher must give them the same story and count the same way, for example mistakes per letter, not per word. Remember this: the text is its own answer key, and a loss only means something when you know what it is counted per.

## Concept

The training text is one very long row of token numbers. You cut windows out of it. For each window, the right answer is the same window moved by one place. Nobody has to label anything: the text itself is the teacher.

And then you have to measure honestly. A loss of 1.6 can be worse than a loss of 4.4, if the two models predict pieces of different size.

## Deep dive

**One window, many exercises.** A window of 128 tokens gives 128 predictions at once: after one token, after two, and so on up to 128. This works only because of the causal mask. With 32 windows, one step contains 4,096 predictions.

**Random for training, fixed for measuring.** For training, every window begins at a random place. For measuring, you go through the validation text from the beginning, always with the same windows. Otherwise, the noise of the choice looks like progress.

**The beginning of a window is harder.** On average, my finished model had a loss of 4.76 after a single token, 3.71 for places 5 to 16, and 3.54 for places 65 to 128. This has a consequence: a model measured with long windows looks better than the same model with short ones. Write down the length next to every loss.

**Three ways to say the same thing:**

- **Loss per token**, in nats: what the program calculates.
- **Perplexity**, `e` to the power of the loss: "as unsure as with this many equal choices". A loss of 3.51 is a perplexity of 34.
- **Bits per character**: all the surprise in the text, divided by its length in characters. `loss × tokens / characters / log(2)`.

Only the last one can be compared between two tokenizers. This is also the number that shows how well the model would compress the text.

**A baseline that hurts.** Before you train, count. How often does each token follow the last one, two or three? My counting model, with careful mixing for rare cases, needs 1.3 seconds of work on this text:

| Model | Loss per token | Bits per character |
|---|---|---|
| knows nothing | 8.32 | 3.43 |
| only how frequent each token is | 6.49 | 2.68 |
| counting, 1 token back | 4.27 | 1.76 |
| counting, 2 tokens back | **3.88** | **1.60** |
| counting, 3 tokens back | 3.93 | 1.62 |
| my GPT, 19 minutes on 2 cores | **3.51** | **1.45** |

(On the test text of WikiText-2.) The GPT is clearly better. But for the first 750 steps, about 7 minutes, it was *not* better than counting. Whoever reports only the GPT keeps silent about how strong the simple solution is.

**Three texts, three jobs.** Train on the first. Decide with the second. Touch the third one once, at the end. And cut between documents, not in the middle of an article. Otherwise, the end of an article is in the training text, and its beginning in the test.

## Technical example

The same sentence, once letter by letter and once in pieces. The probabilities are invented.

```python
import numpy as np

text = "the market opens"
letters = [c for c in text]
pieces = ["the", " market", " open", "s"]
p_letters = [.1, .5, .9, .8, .05, .4, .5, .6, .9, .9, .9, .1, .5, .8, .9, .6]      # invented chances of the right answer
p_pieces = [.05, .02, .03, .6]

for name, parts, p in (("letters", letters, p_letters), ("pieces", pieces, p_pieces)):
    loss = -np.log(p).mean()
    bits = -np.log2(p).sum() / len(text)
    print(f"{name:<8} {len(parts):>2} predictions, loss {loss:.2f}, perplexity {np.exp(loss):5.1f}, bits per character {bits:.2f}")

data = np.arange(20, 33)
x = data[4:4 + 6]
y = data[5:5 + 6]
print("x", x)
print("y", y, "<- one window gives", len(y), "exercises")
```

Running it prints:

```text
letters  16 predictions, loss 0.79, perplexity   2.2, bits per character 1.14
pieces    4 predictions, loss 2.73, perplexity  15.4, bits per character 0.99
x [24 25 26 27 28 29]
y [25 26 27 28 29 30] <- one window gives 6 exercises
```

The letter model has the much smaller loss, and is still worse: it needs more bits for the same text. Many letters are easy to guess, such as the end of a word. These easy points make the average look good.

## Real-life scenario

Two teams at a telecom company build models for customer messages. Team A reports a perplexity of 9, team B one of 100. The director wants to stop team B. What if somebody asks how long the tokens are? Team A uses 300 tokens, with 1.5 characters each on average. Team B uses 16,000, with 3.7 characters. That is 2.1 bits per character for A and 1.8 for B. Team B is clearly better. A number without its unit is not a result.

## Common mistakes

- Comparing losses across tokenizers.
- Other windows at each measurement.
- `y` moved in the wrong direction, or not at all. Then the loss falls to almost 0, since the answer is the input.
- Averaging the averages of batches of different size.
- No baseline.

## Check yourself

1. How many different windows of 128 tokens are there in 3,045,379 tokens?
2. A model has a loss of 4.0 with 3.5 characters per token. How many bits per character is that?
3. Why is the first place of a window the hardest?
4. What if the validation loss is *lower* than the training loss at the beginning of the training? Name a harmless reason.

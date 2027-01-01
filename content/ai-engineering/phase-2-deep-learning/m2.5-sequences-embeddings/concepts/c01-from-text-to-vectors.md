---
id: c01
title: "From text to vectors: the embedding table"
minutes: 50
---

## In plain words

Think of a market where every trader wears a badge with a few numbers on it: how much they sell food, how much cloth, how close they are to the motor park. Traders who do similar business end up with similar badges, even though nobody planned it. An embedding gives every word such a badge, a short list of numbers, and training fills it in. The computer then works with the badges, never with the letters. Remember: a word's number is just its row in a table, and the row is learned from how the word is used.

## Concept

A network can only calculate with numbers. So how do you give it the word "maize"? The first idea is to number the words: maize is 17, yam is 18, Lagos is 19. But then the network would think that yam lies halfway between maize and Lagos. The better idea is to give every word its own small list of numbers, for example 100 of them, and let training choose them. This list is an **embedding**. Words that behave alike end up with similar lists. Every language model begins with exactly this table.

## Deep dive

**Step 1: tokens.** Cut the text into pieces. A piece can be a word, a character, or something between the two. Words are easy to read, but there is always one you have never seen. Characters never surprise you, but the texts become long and each piece means little. Modern models use parts of words. You will build such a tokenizer in Module 3.1.

**Step 2: a vocabulary.** Number the distinct tokens. Rare ones are usually replaced by a special token, `<unk>`, for "unknown". Save the vocabulary together with the model, because the numbers mean nothing without it.

**Step 3: the table.** `nn.Embedding(vocab, dim)` is a matrix with one row per token. Looking up token 17 returns row 17. Nothing more happens.

**It is a linear layer in disguise.** Write token 17 as a **one-hot** vector: all zeros, with a 1 in place 17. Multiply it by the matrix and you get row 17. The lookup is only faster. This also explains the gradient: only the rows that were used in a batch receive one. A rare word is therefore trained rarely, and its vector stays close to its random start.

**How large?** For words, 50 to 300 numbers were common. Large language models use thousands. A larger table can hold finer differences and needs more data. The table can be a big part of a small model: 50,000 tokens times 768 numbers is 38 million parameters.

**Not only for words.** Everything with an identity can have an embedding: products, customers, agents, months, songs. In Module 1.6 you replaced `agent_id` by a smoothed target rate, one number. An embedding gives it several numbers and lets the network choose what they mean. With few rows per category, the simple encoding is still the safer choice.

**Order gets lost.** If you add up or average the vectors of a sentence, "dog bites man" and "man bites dog" become the same. This "bag of words" is a strong baseline for sorting texts by topic. For meaning, you need a model that reads in order. That is what lessons 3 and 4 are about.

**Padding.** Short texts are filled up with a padding token. Use `padding_idx=0` so that it stays zero and is never trained, and use your mask from Module 2.3 so that it does not count in an average.

## Technical example

First, the lookup and the one-hot product give the same result. Then a network learns to predict the temperature from the *name* of a month. It is never told that March comes after February. We look at what it learned about the months.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import math
import torch
from torch import nn

torch.manual_seed(0)
table = nn.Embedding(6, 3)
words = torch.tensor([4, 1, 4])
one_hot = nn.functional.one_hot(words, 6).float()
print("lookup equals one-hot times matrix:", torch.allclose(table(words), one_hot @ table.weight))
table(words).sum().backward()
print("rows with a gradient:", torch.where(table.weight.grad.abs().sum(dim=1) > 0)[0].tolist())

names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
month = torch.randint(0, 12, (3000,))
angle = 2 * math.pi * month / 12
weather = torch.stack([torch.cos(angle), torch.sin(angle)], dim=1) + 0.3 * torch.randn(3000, 2)   # made-up heat and rain

model = nn.Sequential(nn.Embedding(12, 4), nn.Linear(4, 2))
optimizer = torch.optim.Adam(model.parameters(), lr=0.02)
for _ in range(400):
    optimizer.zero_grad()
    ((model(month) - weather) ** 2).mean().backward()
    optimizer.step()

learned = model(torch.arange(12)).detach()                # what the rest of the network sees of each month
distance = torch.cdist(learned, learned).fill_diagonal_(9)
for m in (0, 3, 6):
    print(names[m], "is closest to", " and ".join(sorted(names[i] for i in distance[m].argsort()[:2].tolist())))
```

Running it prints:

```text
lookup equals one-hot times matrix: True
rows with a gradient: [1, 4]
Jan is closest to Dec and Feb
Apr is closest to Mar and May
Jul is closest to Aug and Jun
```

Nobody told the model that December and January are neighbours. As numbers, 11 and 0 are as far apart as possible. The training put them side by side, because they behave alike. The same thing happens with words, only the "behaviour" is which other words appear around them.

## Real-life scenario

A delivery company gives a network the number of each district as an ordinary input: 1 to 240. The model is poor, and it is worst in districts that were added recently. What if the numbering had been alphabetical? The network would still have to believe that district 57 is "a bit more" than 56. They switch to an embedding with 8 numbers per district. The error falls, and a plot of the learned vectors shows groups: harbour, market, new housing. New districts are the remaining problem, because an untrained row is random. They start new rows with the *average* of all known districts and tell the planners that the first weeks are uncertain.

## Common mistakes

- Feeding identity numbers into a network as if they were quantities.
- Saving the model without the vocabulary.
- Building the vocabulary on training *and* test data.
- Letting the padding token count in an average.
- Forgetting what happens to words or customers that appear for the first time.

## Check yourself

1. How many parameters has an embedding table for 30,000 tokens with 256 numbers each?
2. Why does a word that appears once in the training text have an almost random vector?
3. What if you use a vocabulary of characters instead of words? What becomes easier and what becomes harder?
4. When would you prefer a smoothed target rate to an embedding for `agent_id`?

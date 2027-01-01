---
id: c03
title: "Recurrent networks: reading with a memory"
minutes: 60
---

## In plain words

Picture a conductor at the bus park who calls out the stops one by one and keeps a small notebook. At each stop he reads the next name, looks at his notebook, and writes a new short note that mixes the two. He uses the same habit at every stop, so the route can be as long as you like. A recurrent network reads a text the same way: one token, one updated note, again and again. Remember: the note (the hidden state) is the network's only memory, and it is rewritten at every step.

## Concept

To understand a sentence you read from left to right and keep the important things in mind. A **recurrent neural network (RNN)** does the same. It has a **hidden state**, a list of numbers that serves as its memory. At every step it looks at the next token and at its memory, and writes a new memory. The same weights are used at every step, so it can read a text of any length. If it must guess the *next* token at each step, you have a **language model**. And a language model can write.

## Deep dive

**One step.** `h_new = tanh(x @ Wx + h @ Wh + b)`. That is all. `x` is the embedding of the token, and `h` is the memory. The network is "deep" in time: a text of 100 tokens is like a network of 100 layers that share their weights.

**Predicting the next token.** From each memory, a linear layer gives a score for every token of the vocabulary, and the loss is cross-entropy. The targets are the inputs, *moved by one place*: for "maize" the input is `m a i z` and the target is `a i z e`. Every position is a training example, so even a small text contains many.

**Teacher forcing.** In training, the network always sees the *true* previous token, even if its own guess was wrong. This is fast and stable. When it writes on its own, it reads its own output, and one error can lead to the next.

**What is a good loss?** Three numbers give you a scale. *Guessing* costs `log(vocabulary size)`. A **bigram** model, which only looks at the previous token, is the baseline to beat. The best possible loss is the uncertainty of the text itself, its **entropy**. For real text nobody knows it exactly. The loss is often shown as **perplexity**, `exp(loss)`: "as uncertain as a choice among this many tokens".

**Training through time.** The gradient flows back through all steps: *backpropagation through time*. For long texts you cut it into pieces of, for example, 100 tokens. You may carry the memory over to the next piece, but call `h.detach()`, or the graph grows without end.

**Clipping is not optional.** The same matrix is applied again and again, so gradients easily explode. Clip the norm, as in Module 2.2. The opposite problem, gradients that vanish, cannot be clipped away. It is the topic of the next lesson.

**Sampling.** To write, sample a token from the probabilities, feed it back, and repeat. The **temperature** divides the scores before the softmax. Below 1, the model becomes careful and repeats itself. Above 1, it becomes creative and makes mistakes. At 0 it always takes the most likely token. These words mean exactly the same when you call a large model through an API.

**Look at samples, but do not judge by them alone.** Three lucky sentences prove nothing. The loss on held-out text is the measurement.

**Are RNNs still used?** For language, transformers have taken their place. RNNs remain useful for small devices and for streams of sensor data, where every step must be cheap and the memory small. And they are the best way to understand *which problem* attention solves.

## Technical example

An artificial language with four names, three verbs, four crops and three towns. Because we made it ourselves, we know the best possible loss exactly.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import math
import random
import torch
from torch import nn

parts = [["amina", "chidi", "ngozi", "tunde"], ["buys", "sells", "weighs"], ["maize", "yams", "rice", "beans"], ["in kano", "in jos", "in lagos"]]
r = random.Random(0)
text = "\n".join(" ".join(r.choice(p) for p in parts) + "." for _ in range(3000)) + "\n"
chars = sorted(set(text))
number = {c: i for i, c in enumerate(chars)}
data = torch.tensor([number[c] for c in text])
train, val = data[:int(0.9 * len(data))], data[int(0.9 * len(data)):]

counts = torch.ones(len(chars), len(chars))                     # bigram: how often does b follow a?
counts.index_put_((train[:-1], train[1:]), torch.ones(len(train) - 1), accumulate=True)
bigram = -(counts / counts.sum(1, keepdim=True)).log()[val[:-1], val[1:]].mean().item()
best = sum(math.log(len(p)) for p in parts) / (len(text) / 3000)

class CharRNN(nn.Module):
    def __init__(self, vocab, dim=16, hidden=64):
        super().__init__()
        self.embed, self.rnn, self.out = nn.Embedding(vocab, dim), nn.RNN(dim, hidden, batch_first=True), nn.Linear(hidden, vocab)

    def forward(self, x, h=None):
        y, h = self.rnn(self.embed(x), h)
        return self.out(y), h

torch.manual_seed(0)
model = CharRNN(len(chars))
optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
for _ in range(500):
    starts = torch.randint(0, len(train) - 41, (32,))
    chunk = torch.stack([train[s:s + 41] for s in starts])
    loss = nn.functional.cross_entropy(model(chunk[:, :-1])[0].flatten(0, 1), chunk[:, 1:].flatten())
    optimizer.zero_grad()
    loss.backward()
    nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    optimizer.step()

with torch.no_grad():
    rnn = nn.functional.cross_entropy(model(val[None, :-1])[0][0], val[1:]).item()
print(f"guessing {math.log(len(chars)):.2f} | bigram {bigram:.2f} | RNN {rnn:.2f} | best possible {best:.2f}")

@torch.no_grad()
def write(temperature, n=45):
    g, x, h, out = torch.Generator().manual_seed(1), torch.tensor([[number["\n"]]]), None, ""
    for _ in range(n):
        logits, h = model(x, h)
        x = torch.multinomial((logits[0, -1] / temperature).softmax(0), 1, generator=g)[None]
        out += chars[x.item()]
    return out.replace("\n", " / ")

for temperature in (0.3, 1.0, 2.0):
    print(f"temperature {temperature}: {write(temperature)}")
```

Running it prints something close to this:

```
guessing 3.18 | bigram 1.22 | RNN 0.19 | best possible 0.19
temperature 0.3: ngozi weighs yams in jos. / ngozi buys maize in
temperature 1.0: ngozi weighs beans in lagos. / amina buys yams 
temperature 2.0: ngozi weighs beans le wails rice in lagos. / ch
```

The RNN learned the spelling, the grammar and the punctuation from raw characters. Its loss is almost the best possible. What is left is real chance: nobody can know which crop comes next. At temperature 2 you see letters where the model was "too creative". The model did not get worse. We only sampled from less likely letters.

## Real-life scenario

A call centre wants to suggest the next words to its agents. An engineer shows three fluent examples, and the manager is impressed. What if somebody asks for the bigram baseline? On held-out chats the network has a perplexity of 38 and a simple counting model 41. After a look at the data the reason is clear: most chats are short and full of standard phrases, and the training set has only 4,000 of them. They keep the counting model, which answers in a millisecond, and collect more chats before they try again.

## Common mistakes

- Targets that are not moved by one place. The loss becomes almost zero, and the model has learned to copy.
- No gradient clipping.
- Carrying the memory across pieces without `detach()`.
- Judging a language model by nice examples.
- Mixing the texts of training and validation.

## Check yourself

1. Your vocabulary has 65 characters. What is the loss before training?
2. The loss falls to 0.01 on real text after one minute. What went wrong?
3. What if you sample at temperature 0 from a model like this one? What will a long text look like?
4. Why can the same RNN read a text of 10 tokens and one of 10,000?

---
id: c04
title: "LSTMs, and the problem that attention solves"
minutes: 60
---

## In plain words

Imagine passing a message down a long line of people, each one whispering it to the next. After thirty people, little of the first message is left. A plain RNN has the same problem: what it read long ago is whispered through every step, and fades. An LSTM gives the line a notebook with a rule about who may cross things out, so important notes last longer. Attention does something simpler: it keeps every note and lets the reader look back at the one it needs. Remember: fading memory is a property of the design, and training longer does not fix it.

## Concept

"The **cows** that the farmer who lives behind the old market bought last year **are** ill." To choose "are", you must remember "cows" across a long gap. A plain RNN forgets it. Its memory is rewritten at every step, like a small blackboard that everybody writes on. The **LSTM** adds rules about who may erase what, and remembers longer. **Attention** goes another way: keep *all* notes and look back at the one you need. This lesson makes you feel the problem, because then the transformer of Phase 3 is the obvious answer.

## Deep dive

**Why plain RNNs forget.** To learn that step 1 matters for step 50, the gradient must travel back through 50 steps. At each one it is multiplied by the same matrix and by the slope of tanh. You know the result from Module 2.1: it vanishes. The network *could* store the information, but it never receives the signal that it should.

**The LSTM.** It has a second memory, the **cell state**, that runs through time with almost no change. Three **gates**, numbers between 0 and 1, control it:

- the **forget gate** decides how much of the old cell to keep
- the **input gate** decides how much of the new to write
- the **output gate** decides how much of it to show

The update is `cell = forget * cell + input * new`. Look at the plus sign. It is the shortcut from Module 2.4: a road on which the gradient can travel. A **GRU** is a simpler variant with two gates that often works equally well.

**A detail that decides a lot.** If the forget gate starts at 0.5, half of the memory is gone after each step, and after 10 steps a thousandth is left. So start its bias at 1 or higher: "at first, keep everything". Frameworks do not always do this for you. PyTorch does not. In the experiment below, this one number decides how far back the LSTM can learn.

**The bottleneck.** Even a perfect LSTM must press everything it has read into one list of fixed size. In early machine translation, a whole sentence had to fit into the last hidden state. Long sentences were translated badly. The obvious question was: *why not let the decoder look back at all the states?*

**Attention, the short version.** Keep the vector of every token. When you need something, compute a score between your **query** and every token, turn the scores into weights with a softmax, and take the weighted average. The distance no longer matters. Token 1 and token 1,000 are both one step away. There is no memory to overwrite and no long road for the gradient.

**The second reason.** An RNN must finish step 1 before step 2. On a GPU, which can do thousands of things at the same time, this is a waste. Attention computes all positions at once. This speed is what made training on enormous amounts of text possible.

**The price.** Every token compares itself with every other: the work grows with the *square* of the length. And attention alone does not know the order of the tokens, so positions must be added. Much of Phase 3 deals with these two points.

## Technical example

The hardest easy task: the first token is a 0, 1, 2 or 3. Then comes a row of distracting tokens. At the end, name the first one. Guessing gives 0.25. We compare a plain RNN, an LSTM, and a single attention step with a learned query. Each number is the mean accuracy over 3 seeds.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from torch import nn

class Reader(nn.Module):
    def __init__(self, kind, size=32, forget_bias=1.0):
        super().__init__()
        self.kind, self.embed, self.out = kind, nn.Embedding(8, size), nn.Linear(size, 4)
        if kind == "attention":
            self.query = nn.Parameter(torch.zeros(size))
        else:
            self.rnn = (nn.RNN if kind == "RNN" else nn.LSTM)(size, size, batch_first=True)
        if kind == "LSTM":
            with torch.no_grad():
                self.rnn.bias_ih_l0.zero_()
                self.rnn.bias_hh_l0.zero_()
                self.rnn.bias_ih_l0[size:2 * size] = forget_bias      # PyTorch keeps the forget gate here

    def forward(self, x):
        e = self.embed(x)                                             # (B, T, 32)
        if self.kind == "attention":
            weights = (e @ self.query).softmax(dim=1)                 # (B, T)
            return self.out((weights[:, :, None] * e).sum(dim=1))
        return self.out(self.rnn(e)[0][:, -1])                        # only the last memory

def batch(n, gap, g):
    x = torch.randint(4, 8, (n, gap + 1), generator=g)
    x[:, 0] = torch.randint(0, 4, (n,), generator=g)
    return x, x[:, 0].clone()

def score(kind, gap, **kw):
    total = 0
    for seed in range(3):
        torch.manual_seed(seed)
        g, model = torch.Generator().manual_seed(seed), Reader(kind, **kw)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
        for _ in range(500):
            x, y = batch(64, gap, g)
            optimizer.zero_grad()
            nn.functional.cross_entropy(model(x), y).backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
        x, y = batch(1000, gap, g)
        total += (model(x).argmax(1) == y).float().mean().item() / 3
    return total

print("tokens in between    RNN   LSTM (bias 1)   LSTM (bias 3)   attention")
for gap in (5, 20, 40):
    row = [score("RNN", gap), score("LSTM", gap), score("LSTM", gap, forget_bias=3.0), score("attention", gap)]
    print(f"{gap:>17} {row[0]:>6.2f} {row[1]:>15.2f} {row[2]:>15.2f} {row[3]:>11.2f}")
```

Running it prints something close to this:

```
tokens in between    RNN   LSTM (bias 1)   LSTM (bias 3)   attention
                5   1.00            1.00            1.00        1.00
               20   0.50            1.00            1.00        1.00
               40   0.26            0.26            1.00        1.00
```

The plain RNN is lost after 20 tokens. The LSTM remembers longer, and how long depends on one starting value. Attention does not notice the distance at all. In my test with 80 tokens it was still perfect, while both kinds of recurrent network had become unreliable.

Be fair when you retell this. More training or a gentler schedule would help the LSTM further, and this task suits attention well. The point is not that LSTMs cannot remember, but that they must *learn* to carry something, step by step, while attention simply looks.

## Real-life scenario

A company summarizes customer calls with an LSTM. Short calls are good. In long calls, the summary knows how the call ended and forgets why the customer called. What if they double the hidden size? It helps a little, costs four times the work, and the complaint returns with longer calls. A colleague plots the quality against the length of the call: a straight line downward. That plot ends the discussion. They change to a model with attention. The line becomes flat, and a new one appears: the cost per call now grows quickly with the length. Every design moves the problem somewhere. Know where yours went.

## Common mistakes

- Testing a sequence model only on short examples.
- Leaving the forget bias at its default and concluding that "LSTMs do not work".
- Reading the last output although it belongs to padding.
- Believing that attention knows the order of the tokens by itself.
- Forgetting that the cost of attention grows with the square of the length.

## Check yourself

1. Which part of the LSTM plays the role of the residual connection?
2. A forget gate stays at 0.9. How much of the first memory is left after 50 steps?
3. What if you shuffle the distracting tokens in the experiment? Which of the three models can notice?
4. Your texts have 200 tokens now and 20,000 next year. What worries you about an RNN, and what about attention?

# Worked examples: Sequences and embeddings

The Wikipedia results come from my own run of the project on WikiText-2. The other examples use small artificial texts.

## Example 1. The guitar that is a game controller

Nearest words to "guitar" in my skip-gram vectors: *hero, activision, neversoft, dj, controller*.

**Scenario.** A music shop wants to use these vectors for its search. *What happened?* The corpus has several articles about the video game Guitar Hero. The vectors are right about the text and wrong about the world. Before you use any embedding, ask what it has read.

## Example 2. The most famous analogy, tested

| Question | Skip-gram, top 3 | If question words are allowed |
|---|---|---|
| man is to king as woman is to ... | throne, assyrian, hairan | king |
| England is to London as France is to ... | paris, austria, stockholm | london |
| he is to his as she is to ... | her, herself, husband | her |

**Scenario.** *What if a slide shows only the second and third row?* You would believe that analogies work. Ask for the full list, and for the last column.

## Example 3. Counting against learning

Mean neighbour score: random 0.00, skip-gram 0.39, PPMI with SVD 0.48. Both are nearly perfect for numbers (0.98) and poor for sports (0.08).

**Scenario.** A teammate wants to tune the skip-gram for a week. *What do you say?* Two million words are not much, and counting took 4 seconds. More text will probably help more than more tuning.

## Example 4. Three numbers that give a loss its meaning

On the small farm language: guessing 3.18, bigram 1.22, RNN 0.19, best possible 0.19.

```python
import math

for name, loss in (("guessing", 3.18), ("bigram", 1.22), ("RNN", 0.19)):
    print(f"{name:<9} as uncertain as a choice among {math.exp(loss):.1f} letters")
```

It prints:

```text
guessing  as uncertain as a choice among 24.0 letters
bigram    as uncertain as a choice among 3.4 letters
RNN       as uncertain as a choice among 1.2 letters
```

**Scenario.** Somebody reports "a loss of 1.4". *Is it good?* Without the size of the vocabulary and a bigram baseline, nobody can say.

## Example 5. How long is the memory?

With 20 tokens in between, a plain RNN scored 0.50 on average and an LSTM 1.00. With 40 tokens, the LSTM failed (0.26) with a forget bias of 1, and solved the task (1.00) with a bias of 3. One attention step scored 1.00 every time.

**Scenario.** *What if you had tested only the default LSTM?* You would have reported that LSTMs cannot do it. In my first attempt I did exactly this, and I had to correct it. When a well-known method fails completely, suspect your setup before the method.

## Example 6. Temperature

At 0.3 the model writes clean sentences. At 2.0 it writes "beans le wails rice in lagos".

**Scenario.** You extract invoice numbers with a language model. *Which temperature?* 0, because there is one right answer. For ten slogan ideas, go higher.

## Example 7. Who paid whom?

A market association keeps SMS receipts and wants to sort them. A bag of words (lesson 1, exercise 5) counts each word of a message and forgets the order. Here are two receipts that mean opposite things.

```python
from collections import Counter

messages = ["Musa paid Ada for the maize", "Ada paid Musa for the maize", "rain is coming to Oyo this week"]
vocab = sorted({w for m in messages for w in m.lower().split()})
rows = [[Counter(m.lower().split())[w] for w in vocab] for m in messages]

print(len(vocab), "words:", " ".join(vocab))
for m, r in zip(messages, rows):
    print(r, m)
print("first two rows equal:", rows[0] == rows[1])
```

It prints:

```text
13 words: ada coming for is maize musa oyo paid rain the this to week
[1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 0] Musa paid Ada for the maize
[1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 0] Ada paid Musa for the maize
[0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 1] rain is coming to Oyo this week
first two rows equal: True
```

**Scenario.** The association wants to sort the receipts into "payments" and "weather alerts". The bag of words is perfect for that: the first two rows share many words, and the third shares none of them. But for the question "who owes whom?", the two first rows are the same, and no model that sees only these counts can ever tell them apart. *What if* you added the pairs of neighbouring words ("musa paid", "paid ada") as extra columns? Then the rows differ. This trick is called bigrams, and it is a small step towards reading in order.

## Example 8. Meaning from neighbours, counted by hand

Lesson 2 says that words in similar company get similar vectors. Here is the smallest proof: count the neighbours within two places, then compare the rows of the count table with the cosine.

```python
import numpy as np

text = ("we ate yam with stew . we ate rice with stew . we ate beans with stew . "
        "we took a bus to ibadan . we took a taxi to ibadan . we took a bus to oyo").split()
words = sorted(set(text) - {"."})
index = {w: i for i, w in enumerate(words)}
C = np.zeros((len(words), len(words)))
for i, w in enumerate(text):                          # count neighbours at most 2 places away
    for j in range(max(0, i - 2), min(len(text), i + 3)):
        if j != i and w != "." and text[j] != ".":
            C[index[w], index[text[j]]] += 1

unit = C / np.linalg.norm(C, axis=1, keepdims=True)   # every row gets length 1
S = unit @ unit.T                                      # all cosine similarities at once
show = ["yam", "rice", "bus", "taxi", "oyo"]
print("        " + " ".join(f"{w:>5}" for w in show))
for a in show:
    print(f"{a:7} " + " ".join(f"{S[index[a], index[b]]:5.2f}" for b in show))
```

It prints:

```text
          yam  rice   bus  taxi   oyo
yam      1.00  1.00  0.00  0.00  0.00
rice     1.00  1.00  0.00  0.00  0.00
bus      0.00  0.00  1.00  0.94  0.38
taxi     0.00  0.00  0.94  1.00  0.35
oyo      0.00  0.00  0.38  0.35  1.00
```

Nobody told the program that yam and rice are food, or that a bus and a taxi take you somewhere. They have the same neighbours ("ate", "with", "stew"), so their rows point the same way. Oyo is close to bus only because it appeared once right after "bus to".

**Scenario.** A food-delivery start-up in Ibadan wants "rice" to find "jollof" in its menu search. *What if* the menus never mention the two in the same kind of sentence? Then counting cannot connect them, however clever the compression. The text decides what the vectors can know.

## Example 9. Why the memory fades

In lesson 4, the learning signal for an early word passes through one multiplication per step. This example shows what repeated multiplication does, and why a "full" `tanh` unit makes it worse.

```python
import numpy as np

print("one step multiplies the signal by ... and after 10, 30 and 50 steps:")
for factor in (0.5, 0.9, 1.0, 1.1):
    left = [factor ** t for t in (10, 30, 50)]
    print(f"  {factor:3}  ->  " + "  ".join(f"{x:10.3g}" for x in left))

h = np.array([0.0, 0.5, 0.9, 0.99])                   # how "full" a tanh unit is
print("tanh slope 1 - h**2 at h =", h.tolist(), "->", (1 - h ** 2).round(3).tolist())
```

It prints:

```text
one step multiplies the signal by ... and after 10, 30 and 50 steps:
  0.5  ->    0.000977    9.31e-10    8.88e-16
  0.9  ->       0.349      0.0424     0.00515
  1.0  ->           1           1           1
  1.1  ->        2.59        17.4         117
tanh slope 1 - h**2 at h = [0.0, 0.5, 0.9, 0.99] -> [1.0, 0.75, 0.19, 0.02]
```

With a factor of 0.9, about 4 % of the signal survives 30 steps. With 0.5, nothing useful survives 10. With 1.1 it explodes. Only a factor of exactly 1 keeps the signal, and the cell memory of an LSTM is built to stay close to that. A `tanh` unit near 0.99 passes on only 2 % of its gradient, so a saturated network fades even faster.

**Scenario.** Your RNN must connect a customer's name at the start of a long complaint with the word "refund" 40 words later. *What if* you only train for longer? The signal that should connect them is already smaller than rounding error. More epochs cannot learn from a signal that never arrives.

## Example 10. One RNN, six steps

The whole forward pass of lesson 3, with plain arrays: look up a row, mix it with the memory, squash with `tanh`, repeat with the same weights.

```python
import numpy as np

rng = np.random.default_rng(0)
chars = "abn"                                          # a three-letter alphabet
E = rng.normal(size=(3, 2))                            # one row of 2 numbers per letter
Wx, Wh, b = rng.normal(size=(2, 3)), rng.normal(size=(3, 3)) * 0.5, np.zeros(3)

h = np.zeros(3)                                        # the memory starts empty
for c in "banana":
    x = E[chars.index(c)]                              # the embedding lookup: just a row
    h = np.tanh(x @ Wx + h @ Wh + b)                   # the same weights at every step
    print(c, h.round(2))
```

It prints:

```text
b [ 0.61  0.49 -0.42]
a [-0.57 -0.21 -0.48]
n [-0.48 -0.7   0.67]
a [0.86 0.66 0.26]
n [-0.98 -0.7  -0.26]
a [0.93 0.35 0.57]
```

The letter "a" comes three times and gives three different memories, because each time the memory before it was different. That is the whole difference from a bag of words: the state depends on everything read so far, in order.

**Scenario.** An SMS team wants to suggest the next letter of a code. *What if* the memory were reset to zeros at every letter? Then "a" would always produce the same state, and the model would become a bigram table that knows only one letter back.

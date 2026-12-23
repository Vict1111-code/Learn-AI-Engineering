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

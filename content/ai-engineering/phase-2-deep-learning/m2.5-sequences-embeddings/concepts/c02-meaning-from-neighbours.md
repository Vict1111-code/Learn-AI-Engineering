---
id: c02
title: "Meaning from neighbours: counting, skip-gram and their limits"
minutes: 75
---

## In plain words

If a new student always sits with the footballers, eats with them and talks about last night's match, you can guess that this student plays football, without asking. Words are the same. A word that keeps turning up beside "ate", "bowl" and "soup" is probably food. So we count, or learn, which words keep company, and give words with the same company similar lists of numbers. Remember: the vectors only know the company that words kept in *your* text, not the world itself.

## Concept

"I ate a bowl of *fufu* with soup." Even if you have never seen the word, you know it is food. You learned that from the words around it. This is the whole idea: **a word is known by the company it keeps.** Give words that appear in similar surroundings similar vectors, and the vectors begin to carry meaning. No labels are needed, only text. The results are useful, sometimes astonishing, and often misunderstood. This lesson shows both sides.

## Deep dive

**Way 1: count.** Make a table: how often does word `j` stand within five places of word `i`? Raw counts are ruled by "the" and "of", so ask a better question: how much *more often than by chance*? That is **PMI**, `log(P(i, j) / (P(i) * P(j)))`. Negative values are set to zero (**PPMI**). Then compress each long row to about 100 numbers with SVD, a standard tool of linear algebra that keeps the strongest patterns.

**Way 2: guess.** **Skip-gram** takes a word and tries to recognize its real neighbours among random words. For a real pair it pushes the two vectors together, for random pairs apart (**negative sampling**). This is the best-known member of the *word2vec* family. It needs no table and can learn from a stream of text.

**They are close relatives.** Researchers have shown that skip-gram with negative sampling does something very similar to compressing a PMI table. On small texts, counting is often as good or better. Try it first.

**Cosine similarity.** Compare directions, not lengths: `a · b / (|a| |b|)`. It is 1 for the same direction and 0 for unrelated ones. Scale all vectors to length 1 once, and a matrix product gives all similarities at a stroke. This is how the vector search of Phase 4 works.

**Useful details.** A small window (2) finds words with the same *role*, and a large one (10) finds words of the same *topic*. Very frequent words are thinned out. Words that appear only a few times get poor vectors, so leave them out of any conclusion.

**The famous analogy, honestly.** "King minus man plus woman gives queen." Three warnings. First, the usual code *forbids* the three question words as answers. Without that rule, the nearest word is very often "king" itself. Second, it works for some relations and fails for most. Third, it needs a great deal of text. In my own run on two million words of Wikipedia, "queen" did not appear among the top three at all, while "England is to London as France is to" gave "Paris".

**Similar does not mean the same.** "Good" and "bad" are close, because they stand in the same places. "Hot" and "cold" too. If your search must tell them apart, embeddings of this kind will disappoint you.

**The vectors are a mirror of the text.** If the texts speak of doctors as men and of nurses as women, the vectors do as well, and everything built on top inherits it. If the texts contain a hundred articles about one video game, the vectors know that game. Always ask *which text*.

**One vector per word is not enough.** "Bank" of a river and "bank" with money share one vector, a mixture that fits neither. The models of Phase 3 compute a *new* vector for each word in each sentence. That is the main thing attention adds.

## Technical example

A tiny artificial language with crops, towns and verbs. We count neighbours, once raw and once as PPMI, and ask for the nearest words.

```python
import random
import numpy as np

r = random.Random(0)
crops, towns = ["maize", "yams", "rice", "beans"], ["kano", "jos", "lagos", "enugu"]
lines = []
for _ in range(3000):
    if r.random() < 0.5:
        lines.append(f"the farmer sells the {r.choice(crops)} by the bag".split())
    else:
        lines.append(f"the bus goes to {r.choice(towns)} in the morning".split())
vocab = sorted({w for line in lines for w in line})
index = {w: i for i, w in enumerate(vocab)}

C = np.zeros((len(vocab), len(vocab)))
for line in lines:
    for i, w in enumerate(line):
        for j in range(max(0, i - 2), min(len(line), i + 3)):
            if i != j:
                C[index[w], index[line[j]]] += 1

expected = np.outer(C.sum(axis=1), C.sum(axis=0)) / C.sum()
ppmi = np.maximum(np.log(np.where(C > 0, C, expected) / expected), 0)
U, S, _ = np.linalg.svd(ppmi)
E = U[:, :6] * np.sqrt(S[:6])
E /= np.linalg.norm(E, axis=1, keepdims=True)

print("raw counts, strongest partner of maize:", vocab[C[index["maize"]].argmax()])
for word in ("maize", "jos"):
    order = np.argsort(-(E @ E[index[word]]).round(6), kind="stable")
    print(f"nearest to {word}:", sorted([vocab[i] for i in order if vocab[i] != word][:3]))
print("maize and yams ever side by side:", int(C[index["maize"], index["yams"]]), "times")
```

Running it prints:

```text
raw counts, strongest partner of maize: the
nearest to maize: ['beans', 'rice', 'yams']
nearest to jos: ['enugu', 'kano', 'lagos']
maize and yams ever side by side: 0 times
```

"Maize" and "yams" never appear in the same sentence, and still they are nearest neighbours. They are alike because they are *replaceable*, not because they meet. Raw counts would have paired maize with "the".

## Real-life scenario

A job platform uses word vectors to match applicants to jobs. It finds "software developer" for "programmer", and everybody is happy. Then a journalist tests it: with "she" in the text, the same CV gets more office jobs and fewer engineering jobs. What if the team had measured this before the launch? The test is simple: swap the words, and compare the ranking. They had only checked the average quality. They repair the inputs, add the swap test to every release, and learn that "we did not use gender as a feature" proves nothing when the vectors carry it inside.

## Common mistakes

- Claiming that analogies "work" after showing three that do.
- Trusting the vectors of rare words.
- Comparing vectors from two separate training runs. The axes have no fixed meaning.
- Expecting opposites to be far apart.
- Not asking what the training text was.

## Check yourself

1. Why does PPMI divide by the frequencies of both words?
2. Two words never occur together. How can their vectors be similar?
3. What if you double the window from 5 to 10? Which kind of neighbours will you see more often?
4. Your vectors say that "guitar" is closest to "hero" and "controller". What do you suspect about the text?

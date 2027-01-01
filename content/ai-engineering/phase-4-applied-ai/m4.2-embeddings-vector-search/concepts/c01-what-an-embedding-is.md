---
id: c01
title: "What an embedding is, and how to compare two of them"
minutes: 60
---

## In plain words

Picture a huge market where every stall is placed by what it sells, not by who came first. Tomato sellers stand together, pepper sellers stand next to them, and the phone repairers are far away at the other end. An embedding gives every piece of text a spot in such a market: texts that mean similar things stand close together, even if they use different words. You never read one number of the spot on its own; you only ask how close two spots are. **Remember: an embedding turns meaning into a position, and search becomes "who stands nearest?"**

## Concept

An **embedding** is a list of numbers that stands for the meaning of a piece of text (or an image, or a song). A model reads the text and returns, say, 768 numbers. Texts that mean similar things get lists that point in similar directions, even when they share no words: "my parcel never came" and "the delivery did not arrive" end up close together, while "my parcel is too heavy to lift" ends up further away even though it shares the word "parcel".

Think of it as a map. Every text is a point on the map, and the map is drawn so that distance means "how different in meaning". You cannot read a single number on its own ("number 312 means anger"), but you can measure how far apart two points are. Almost everything in this module, search, recommendations, duplicate detection and clustering, comes down to that one measurement: **which points are closest to this one?**

## Deep dive

**Three ways to measure closeness.**

- **Dot product**: multiply the two lists number by number and add up the results. Large means similar. It grows with the length of the vectors, so a long vector can look similar to everything.
- **Cosine similarity**: the dot product divided by both lengths. It only looks at direction, from -1 (opposite) through 0 (unrelated) to 1 (same direction). This is what most text search uses.
- **Euclidean distance**: the straight-line distance between the two points. Small means similar.

**Normalise once, and the three agree.** If you divide every vector by its length (so its length becomes 1), cosine similarity and the dot product give the same number, and Euclidean distance gives the same ranking: for unit vectors, distance² = 2 − 2 × cosine. Most embedding APIs already return unit vectors; check the documentation, or simply normalise yourself when you store them. Then you can use the dot product, which is the cheapest to compute, everywhere.

**What the numbers mean, and what they do not.**

- Similarity scores are **relative**, not absolute. A cosine of 0.82 can be "almost identical" with one model and "barely related" with another. Many models never produce scores below about 0.2 for real text, because all text sits in one corner of the space. So never hard-code a threshold you have not measured on your own data with your own model.
- Vectors from **different models cannot be compared**, not even two versions of the same model. Their maps are drawn differently. If you change model, you re-embed everything.
- "Similar" means "similar for this model". A general model thinks "cancel my order" and "place my order" are fairly close: same topic, same words, opposite intent. Measure on your own queries before you trust it (lesson 3).

**Sizes.** Typical text embeddings have between 384 and 3,072 numbers (the **dimension**). Each number is usually stored as a 4-byte float, so one 1,536-dimension vector takes 6 KB, and a million of them take about 6 GB. That arithmetic decides a lot of design in lesson 4.

## Technical example

Three tiny made-up vectors (real ones have hundreds of numbers, but the arithmetic is the same):

```python
import math

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return math.sqrt(dot(a, a))

def cosine(a, b):
    return dot(a, b) / (norm(a) * norm(b))

parcel_missing = [0.9, 0.1, 0.3]
delivery_late = [0.8, 0.2, 0.4]
cake_recipe = [0.1, 0.9, 0.0]

print(round(cosine(parcel_missing, delivery_late), 3))
print(round(cosine(parcel_missing, cake_recipe), 3))
long = [x * 10 for x in delivery_late]          # same direction, ten times longer
print(round(dot(parcel_missing, delivery_late), 2), round(dot(parcel_missing, long), 2))
print(round(cosine(parcel_missing, long), 3))
```

It prints:

```text
0.984
0.208
0.86 8.6
0.984
```

The dot product grew ten times when the vector got longer, but the cosine did not move: cosine only cares about direction. After normalising, the dot product *is* the cosine:

```python
import math

def unit(a):
    n = math.sqrt(sum(x * x for x in a))
    return [x / n for x in a]

a, b = unit([0.9, 0.1, 0.3]), unit([0.8, 0.2, 0.4])
d = sum(x * y for x, y in zip(a, b))
dist2 = sum((x - y) ** 2 for x, y in zip(a, b))
print(round(d, 3), round(dist2, 3), round(2 - 2 * d, 3))
```

It prints:

```text
0.984 0.033 0.033
```

## Real-life scenario

A school in Enugu builds a "find a similar past question" tool for exam revision. The first version uses the dot product on vectors that were never normalised. Long questions, with many words, get longer vectors, and they come first for every search, so students keep seeing the same three essay questions whatever they type. Normalising every vector when it is stored fixes it in one line.

What if they had also set a rule "only show results with similarity above 0.8", copied from a blog post about another model? With their model, related questions score between 0.55 and 0.7, so the tool would show nothing at all, and the team would conclude that embeddings "do not work". The threshold has to be measured on their own questions, with their own model.

## Common mistakes

- Using the dot product on vectors that are not normalised, so long texts win every search.
- Copying a similarity threshold from another model or another dataset.
- Mixing vectors from two models, or two versions of one model, in one index.
- Reading meaning into single numbers of a vector.
- Forgetting the storage arithmetic: dimensions × 4 bytes × number of texts.

## Check yourself

1. Why do cosine similarity and the dot product give the same number for unit vectors?
2. A vector is doubled in length. Which of the three measures change, and which do not?
3. What if you upgrade your embedding model but keep the old vectors in the index? What goes wrong, and how would you notice?
4. How much memory do two million 768-dimension float32 vectors need?

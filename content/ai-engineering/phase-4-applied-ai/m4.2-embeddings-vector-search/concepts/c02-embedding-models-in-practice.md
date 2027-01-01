---
id: c02
title: "Embedding models in practice: how they learn, how to choose, how to run them"
minutes: 70
---

## In plain words

An embedding model is the person who decides where each stall stands in the market. Different people arrange the market differently, so a position from one arranger means nothing on another arranger's map. Some arrangers are fast and cheap, some are careful and expensive, and some only read the first page of a long letter. You pick one, write down which one you used next to every position, and keep a copy of every position so you never pay to place the same stall twice. **Remember: every vector belongs to the exact model and version that made it.**

## Concept

An embedding model is a neural network, usually a transformer like the ones in Phase 3, that ends with one vector per text instead of one next token. It learns its map from millions of **pairs** of texts that belong together: a question and its answer, a title and its article, two ways of saying the same thing. Training pulls the vectors of each pair together and pushes them away from everything else in the batch. The result is a model that puts "texts that would answer each other" close together.

In practice you rarely train one. You choose one, call it through an API or run it yourself, and then you own the consequences: its size, its cost, the length of text it can read, and the fact that every vector in your index depends on that exact model version.

## Deep dive

**How they are trained, in one paragraph.** Take a batch of, say, 512 pairs (query, matching passage). Embed all of them. For each query, its own passage is the right answer and the other 511 passages are wrong answers ("in-batch negatives"). The loss, called a contrastive loss, rewards the model when the right passage has the highest similarity. Better models add **hard negatives**: passages that look relevant but are not, such as an article about *cancelling* a subscription for a query about *pausing* one. This is why these models are good at topic and paraphrase, and weaker at fine differences that the training pairs did not teach, like negation or numbers.

**Bi-encoders and cross-encoders.** An embedding model is a *bi-encoder*: it reads the query and each document separately, so you can embed your documents once, ahead of time. A *cross-encoder* reads the query and a document together and outputs one relevance score. It is more accurate and far slower, because nothing can be computed ahead of time. Real systems use both: the bi-encoder finds 50 candidates in milliseconds, and a cross-encoder **reranks** them (Module 4.3).

**How to choose a model.** Ask five questions, in this order:

1. **Does it work on my data?** Public leaderboards such as MTEB rank models over many tasks, which is a good starting list, not an answer. Build a small set of your own queries with known right answers (lesson 3) and measure two or three candidates.
2. **Languages.** If your users write in Yoruba, Hausa, Pidgin or French as well as English, pick a multilingual model and test it on those queries specifically.
3. **Maximum input length.** Text past the limit is cut off silently, usually between 512 and 8,192 tokens. Long documents must be split into chunks first (Module 4.3).
4. **Dimension and cost.** More dimensions usually help a little and always cost memory. Some models are trained so that the first part of the vector is useful on its own ("Matryoshka" embeddings, after the Russian dolls): you can keep the first 256 of 1,536 numbers, normalise again, and lose surprisingly little. OpenAI's `text-embedding-3` models accept a `dimensions` parameter for this.
5. **Where it runs.** An API is simple and costs per token; an open model (for example from the sentence-transformers library) runs on your own machine, keeps data in-house and costs hardware.

**Instructions and prefixes.** Many open models expect a short prefix that says what the text is, for example `query: ` and `passage: ` for the E5 family. Queries and documents are different kinds of text, and the model was trained to treat them differently. Leaving the prefix out is a common cause of "this model is worse than the leaderboard says". Read the model card.

**Running it well.**

- **Batch** many texts into one call; it is much faster and often cheaper per text.
- **Cache** by a hash of (model name, model version, text). The same text with the same model always gives the same vector, so never pay for it twice.
- **Store the model name and version next to every vector**, and the date. When you change model, you build a new index next to the old one, compare them on your test queries, and switch over in one step.
- Embedding is cheap per text but not free at scale. Do the arithmetic before you embed a whole archive.

## Technical example

How much does it cost to embed a help centre, and how much memory does the index need? The prices here are made up for the arithmetic; look up your provider's.

```python
articles = 12_000
tokens_per_article = 900
price_per_million = 0.02          # dollars, an example price
dims = 1536

tokens = articles * tokens_per_article
print(f"{tokens:,} tokens, about ${tokens / 1e6 * price_per_million:.2f} to embed once")
print(f"{articles * dims * 4 / 1e6:.1f} MB of float32 vectors")
print(f"{articles * 256 * 4 / 1e6:.1f} MB if you keep 256 dimensions")
```

It prints:

```text
10,800,000 tokens, about $0.22 to embed once
73.7 MB of float32 vectors
12.3 MB if you keep 256 dimensions
```

Embedding a whole help centre once is cheap. Embedding every user query is a cost per request, like the model calls of Module 4.1. The memory is what grows with your data.

Truncating a vector: keep the first part, then normalise again, or the dot product stops being a cosine.

```python
import math

def unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]

full = unit([0.5, -0.3, 0.6, 0.1, 0.05, -0.02])
short = full[:3]
print(round(math.sqrt(sum(x * x for x in short)), 3))
print([round(x, 3) for x in unit(short)])
```

It prints:

```text
0.991
[0.598, -0.359, 0.717]
```

With a real API (needs a key, so it is not run here):

```python
# Needs the internet and OPENAI_API_KEY.
from openai import OpenAI

response = OpenAI().embeddings.create(model="text-embedding-3-small", dimensions=256,
                                      input=["my parcel never came", "the delivery did not arrive"])
print(len(response.data), len(response.data[0].embedding), response.usage.total_tokens)
```

## Real-life scenario

A fintech support team in Lagos embeds 40,000 past chat transcripts with an English-only model. Searches in English work well. Searches in Pidgin ("my money don comot but e no reach") return random results, and agents stop using the tool. A one-afternoon test with 30 real Pidgin queries would have shown it before launch, and pointed them to a multilingual model.

What if, a year later, they switch to a newer model but only embed *new* transcripts with it, keeping the old vectors? Old and new vectors live on two different maps. Searches now mostly return new transcripts, because the query is on the new map, and nobody can explain why last year's answers vanished. The fix is a full re-embed into a new index, with the model version stored on every row.

## Common mistakes

- Picking a model from a leaderboard without testing it on your own queries and languages.
- Forgetting the query and passage prefixes that the model card asks for.
- Embedding long documents whole, so everything after the length limit is silently ignored.
- Not storing the model name and version with each vector.
- Truncating Matryoshka vectors without normalising them again.
- Embedding the same text again and again instead of caching it.

## Check yourself

1. Why can a bi-encoder search millions of documents fast, while a cross-encoder cannot?
2. What are in-batch negatives and hard negatives, and what does each teach the model?
3. What if your documents are 3,000 tokens long and the model reads 512? What does the model see?
4. Write down the cache key you would use for embeddings, and say why each part is in it.

---
id: c03
title: "Better retrieval: query rewriting, reranking, diversity and the token budget"
minutes: 70
---

## In plain words

Asking a librarian "and that one?" gets you nowhere; asking "Do you have the 2024 edition of the tax guide?" gets you the book. Rewriting the question first is the same idea. Then the librarian brings twenty books, and a careful helper reads the first page of each and puts the best ones on top, which is reranking. Your bag only holds five books, so you skip copies of the same book and take five different useful ones. **Remember: improve the question before the search, and choose carefully what reaches the model after it.**

## Concept

Module 4.2 gave you hybrid search. In a RAG system you can do better still, because you control what happens **before** the search (the query) and **after** it (which of the candidates reach the model). Three techniques carry most of the gain:

- **Rewrite the query** so it looks more like the documents: expand abbreviations, fix spelling, split a two-part question, or use the conversation to resolve "it" and "that one".
- **Rerank** a wide set of candidates with a slower, more accurate model, so the best passages come first.
- **Select** the final passages to fit a token budget, without wasting room on near-duplicates.

The rule from lesson 1 still holds: the model can only use what you give it. These steps decide what that is.

## Deep dive

**Query rewriting.** Users write "it's still not come", "NPO rules?", or "and for business loans?" after a question about microloans. Searching those strings directly works badly. Common fixes:

- **Conversation-aware rewrite**: ask a small, cheap model to turn the latest message plus the recent conversation into one standalone search query ("What is the repayment period for business loans?").
- **Multi-query**: generate three or four phrasings, search each, and fuse the lists with RRF (Module 4.2). Different phrasings find different passages.
- **Decomposition**: split "Can I get a refund and change my delivery address?" into two searches.
- **HyDE** (hypothetical document embeddings): ask a model to write a short *imagined answer*, then search with that. An answer looks more like a document than a question does. It costs an extra call and can mislead when the imagined answer is wrong, so measure it.

Every rewrite adds latency and cost and can drift away from what the user meant. Log the original and the rewritten query, and evaluate both.

**Reranking.** A bi-encoder (embedding model) reads the query and each passage separately; a **cross-encoder** reads them together and scores how well this passage answers this query. It is much more accurate and much slower, so you use it only on the top 20 to 50 candidates from hybrid search. Rerankers are available as open models (for example through sentence-transformers) and as APIs. Reranking usually improves the order of the top few results more than any change to the embedding model, and it is the standard second stage of serious retrieval systems.

**How many passages?** More passages raise the chance that the answer is included (recall) and also add noise, cost and latency, and models get worse at using information buried in the middle of long inputs (lesson 4). A common setup: retrieve 30, rerank, then keep passages until the budget is used, typically 3 to 8 passages or 1,500 to 4,000 tokens. Set a **minimum score** too: if even the best passage scores low, it is better to send nothing and let the model say "I could not find this" than to send noise.

**Diversity (MMR).** Search often returns several near-identical chunks: the same paragraph from two versions of a document, or overlapping windows. Sending all of them wastes the budget. **Maximal marginal relevance** picks passages one at a time; each time it chooses the passage with the best balance of "relevant to the query" and "different from what is already chosen":

`MMR(d) = λ × relevance(d) − (1 − λ) × max similarity(d, already chosen)`

With λ = 1 it is plain ranking; lower λ values push for variety. Values around 0.5 to 0.7 are typical.

**Routing.** Not every question should go to the same index. "What is my balance?" needs a tool call (Module 4.4); "what is the refund policy?" needs the policy index; "hello" needs no retrieval at all. A small classifier or a cheap model can **route** each question first.

## Technical example

MMR on a tiny example. Relevance scores come from a reranker; the similarity table says which passages say almost the same thing:

```python
relevance = {"refund-v2": 0.92, "refund-v1": 0.90, "bank-times": 0.70, "wallets": 0.55}
similar = {frozenset({"refund-v2", "refund-v1"}): 0.97, frozenset({"refund-v2", "bank-times"}): 0.40,
           frozenset({"refund-v1", "bank-times"}): 0.38, frozenset({"refund-v2", "wallets"}): 0.30,
           frozenset({"refund-v1", "wallets"}): 0.31, frozenset({"bank-times", "wallets"}): 0.20}

def mmr(k, lam):
    chosen = []
    while len(chosen) < k:
        def value(d):
            penalty = max((similar[frozenset({d, c})] for c in chosen), default=0.0)
            return lam * relevance[d] - (1 - lam) * penalty
        best = max((d for d in relevance if d not in chosen), key=value)
        chosen.append(best)
    return chosen

print(mmr(3, lam=1.0))
print(mmr(3, lam=0.6))
```

It prints:

```text
['refund-v2', 'refund-v1', 'bank-times']
['refund-v2', 'bank-times', 'wallets']
```

Plain ranking spends a second slot on an older copy of the same refund text. MMR replaces it with the wallets passage, which adds new information. Exercise 2 adds a token budget and a minimum score.

## Real-life scenario

A telecom company in Port Harcourt runs a RAG assistant for its call-centre agents. Agents type fragments mid-call: "porting fee?", "and for postpaid?". Retrieval recall on real agent queries is 0.58. The team adds a conversation-aware rewrite with a small model (recall 0.74), multi-query with RRF (0.81), and a cross-encoder reranker that moves the right passage into the top 3 far more often. Each step was measured on the same 120 logged agent queries, and each one stayed because the numbers said so.

What if they had only upgraded to a bigger generation model? Answers would have become more fluent and stayed just as wrong whenever the passage was missing, because no model can quote a page it never received.

## Common mistakes

- Searching raw follow-up messages ("and for postpaid?") without the conversation's context.
- Adding query rewriting, HyDE or multi-query without measuring whether recall improves.
- Reranking only the top 5 from search, which cannot fix a passage ranked 12th. Rerank a wide set.
- Filling the budget with near-duplicate chunks.
- Always sending passages, even when the best score is low, so the model answers from noise.
- Sending every question to retrieval, including greetings and questions that need a tool.

## Check yourself

1. Why does a cross-encoder rank better than an embedding model, and why can you not use it for the whole search?
2. What does λ control in MMR? What happens at λ = 1?
3. What if your best passage has a very low score? What should the system do?
4. Rewrite "and for business loans?" into a standalone query, given that the previous question was about microloan repayment periods.

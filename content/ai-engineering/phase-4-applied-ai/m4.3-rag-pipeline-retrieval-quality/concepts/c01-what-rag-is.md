---
id: c01
title: "What RAG is, when to use it, and the whole pipeline in one picture"
minutes: 55
---

## In plain words

Think of a new customer-service worker on their first day. They speak well, but they do not know the company's rules yet. So before answering each customer, they look up the right page in the company handbook, read it, and answer from that page, pointing to where it says so. That is RAG: first find the pages, then let the model answer from them. If the worker opens the wrong page, even the best speaker gives a wrong answer. **Remember: most bad RAG answers come from finding the wrong pages, not from the model.**

## Concept

A language model only knows what was in its training data, up to its training date. It does not know your company's refund policy, last week's price list, or the notes from this morning's meeting. **Retrieval-augmented generation (RAG)** fixes this without retraining the model: when a question comes in, your code first **retrieves** the few passages from your own documents that are most likely to contain the answer (the search of Module 4.2), puts them into the prompt, and asks the model to answer **using only those passages**, and to say which ones it used.

It is an open-book exam. The model is the student who writes well; your search engine is the student's ability to find the right page in the book. If the right page is not found, the best writer in the world will either refuse or make something up. That is the most important sentence in this module: **most RAG failures are retrieval failures.**

## Deep dive

**The pipeline, in two halves.**

*Ahead of time (indexing):*

1. **Load** documents: PDFs, web pages, Word files, database rows, tickets.
2. **Clean and split** them into chunks of a few hundred tokens, keeping useful metadata (title, section, date, who may see it). Lesson 2.
3. **Embed** each chunk and store it in an index, together with a keyword index for hybrid search (Module 4.2).

*For every question (querying):*

4. Optionally **rewrite the query**: fix spelling, expand abbreviations, split a two-part question. Lesson 3.
5. **Retrieve** candidates (say 30) with hybrid search and filters.
6. **Rerank** them with a cross-encoder and keep the best few (say 5) that fit your token budget. Lesson 3.
7. **Assemble the prompt**: instructions, the numbered passages, the question. Lesson 4.
8. **Generate** an answer with citations, or a clear "I could not find this in our documents".
9. **Check and log**: are the citations real, is every claim supported, what did it cost? Lesson 5.

**When RAG is the right tool.**

- The knowledge **changes** (prices, policies, stock, news). Update the index, not the model.
- You need **sources**: a support agent, a lawyer or a doctor must be able to check where an answer came from.
- Different users may see **different documents**. Retrieval can filter by permission; a model's weights cannot.
- The knowledge is **too large** for one prompt, or too expensive to send in full every time.

**When it is not.**

- To change *how* the model writes or behaves (tone, format, a narrow skill), fine-tuning or better prompts (Module 4.1) are the tools. RAG adds knowledge, not skills.
- For a handful of short documents that always matter, just put them in the prompt, and let prompt caching (Module 4.1) make it cheap. Long-context models make this option bigger every year, but they still cost more per question, get slower, and still miss facts buried in the middle of very long inputs (lesson 4).
- When the answer needs a calculation or live data, give the model a tool (Module 4.4) instead of a passage.

**Where it goes wrong.** Each step can fail on its own: the document was never loaded; it was split in the middle of a table; search missed it; it was found but reranked away; it was in the prompt but the model ignored it; the model answered from its own memory instead; the answer was right but the citation pointed to the wrong passage. You can only fix what you can see, so log every step, and measure retrieval and generation separately (lesson 5).

## Technical example

The smallest possible RAG loop, with a toy keyword retriever and a pretend model, so you can see the shape before the real parts arrive:

```python
docs = {
    "refunds#1": "Refunds go back to the card or wallet you paid with. Bank refunds can take 10 working days.",
    "delivery#1": "Riders deliver between 9am and 6pm. If you are still waiting after 3 days, contact us.",
    "account#1": "After 5 wrong PIN attempts your account is locked for 30 minutes.",
}

def retrieve(question, k=2):
    words = set(question.lower().replace("?", "").split())
    score = {d: len(words & set(t.lower().replace(".", "").split())) for d, t in docs.items()}
    return [d for d in sorted(score, key=lambda d: (-score[d], d)) if score[d] > 0][:k]

def build_prompt(question, ids):
    sources = "\n".join(f"[{i + 1}] {docs[d]}" for i, d in enumerate(ids))
    return ("Answer only from the sources. Cite them like [1]. If they do not contain the answer, say so.\n\n"
            f"Sources:\n{sources}\n\nQuestion: {question}")

question = "How long do bank refunds take if you are still waiting?"
ids = retrieve(question)
print(ids)
print(build_prompt(question, ids))
```

It prints:

```text
['delivery#1', 'refunds#1']
Answer only from the sources. Cite them like [1]. If they do not contain the answer, say so.

Sources:
[1] Riders deliver between 9am and 6pm. If you are still waiting after 3 days, contact us.
[2] Refunds go back to the card or wallet you paid with. Bank refunds can take 10 working days.

Question: How long do bank refunds take if you are still waiting?
```

The delivery passage came **first**, although it says nothing about refunds: it shares five common words with the question ("if", "you", "are", "still", "waiting"), and the refund passage shares only four. A plain word count knows nothing about meaning or about which words are rare. A real pipeline uses embeddings, BM25 (which weights rare words like "refunds" and "bank" far above "you") and a reranker to put the right passage first, and the model's instructions to ignore what does not help.

## Real-life scenario

A microfinance bank in Kano builds an assistant for loan officers, over 300 pages of lending policy. The first version sends each question straight to a large model, without retrieval. It answers fluently and confidently, and the maximum loan size it quotes comes from some other bank's policy in its training data. Two officers repeat it to customers before anyone notices.

What if the bank had started with RAG and citations? The officer would see "[2] Lending policy, section 4.3" under every answer and could open it. A wrong answer becomes visible in seconds, and the fix is to correct or add a document, not to argue with a model.

## Common mistakes

- Blaming the model when the right passage was never retrieved.
- Using RAG to change style or behaviour, which is a prompt or fine-tuning problem.
- Sending whole documents when a few chunks would do, paying for tokens the model then ignores.
- Not logging the retrieved passages, so nobody can explain a bad answer later.
- Treating "the model answered" as success, without checking that the answer is supported.

## Check yourself

1. Name the nine steps of the pipeline and say which happen ahead of time.
2. Give one situation where RAG is the right tool and one where fine-tuning is.
3. What if the right passage is retrieved but ranked sixth, and you only send five? What does the model see?
4. Why are citations useful even when the answer is right?

---
id: c02
title: "Ingestion and chunking: turning documents into good passages"
minutes: 70
---

## In plain words

Imagine cutting a long recipe book into index cards so a cook can grab just the card they need. If you cut in the middle of a step, one card says "add the" and the next says "pepper and stir", and neither card is any use alone. If the cards are too big, each one mixes three recipes and the cook grabs the wrong one. Good cards hold one idea each, and carry the recipe's name at the top so they make sense on their own. **Remember: each chunk should answer one kind of question and make sense without its neighbours.**

## Concept

Before anything can be retrieved, your documents must be turned into **chunks**: short passages, each small enough to embed well and to fit several into a prompt, and each large enough to make sense on its own. This step is boring to build and decides a surprising share of your final quality. A chunk that cuts a sentence in half, separates a table from its heading, or mixes two unrelated topics will be found for the wrong questions and missed for the right ones.

The goal is simple to say: **each chunk should answer one kind of question, and should carry enough context to be understood without its neighbours.**

## Deep dive

**Loading and cleaning.** Real documents are messy. PDFs come out with page numbers, headers and footers in the middle of sentences, columns read in the wrong order, and tables flattened into soup. HTML carries menus and cookie banners. Remove the repeated noise, keep the structure (headings, lists, tables), and record where each piece came from: file, page, section, URL, last-modified date. For scanned PDFs you need OCR, and you should check a sample by eye, because OCR errors become retrieval errors.

**Chunk size.** There is no universal best size. Typical values are 200 to 800 tokens.

- **Too small** (one sentence): the chunk lacks context. "It is 10 working days" matches nothing useful and means nothing when retrieved.
- **Too large** (whole pages): one chunk covers several topics, its embedding becomes a blurry average, and every retrieved chunk spends hundreds of tokens of your budget on text the question does not need.

Pick a starting size, then measure retrieval recall on your golden questions (Module 4.2, lesson 3) for two or three sizes. That one experiment beats any rule of thumb.

**Overlap.** A sliding window with some overlap (say 10 to 20% of the chunk) means a sentence near a boundary appears in both neighbouring chunks, so it is not lost. Overlap costs storage and can produce near-duplicate results, which you then remove at retrieval time.

**Structure-aware chunking.** Better than cutting every N tokens: split on the document's own structure. Cut at headings first; if a section is still too long, cut at paragraphs; only cut inside a paragraph as a last resort. Keep each table whole, or turn each row into a sentence. Keep a list with its introduction.

**Give every chunk its context.** A chunk from page 40 that says "the limit is ₦500,000" is useless if nobody knows which limit. Two cheap fixes:

- Prepend the **heading path**: "Lending policy > Section 4 Microloans > 4.3 Limits: the limit is ₦500,000...". Embed and show this text.
- Store **metadata**: document title, section, date, language, product, who may see it. Use it for filters and for citations.

A more expensive fix, *contextual retrieval*, asks a model to write one or two sentences of context for each chunk ("This chunk is from the 2026 lending policy and describes limits for first-time microloans") before embedding. Anthropic reported large drops in retrieval failures with it; it costs one model call per chunk at indexing time, which prompt caching makes cheaper.

**Parent and child chunks.** Search with small chunks (precise matching), but send the model the larger **parent** section they came from (enough context). Store the link from child to parent.

**Keeping the index fresh.** Documents change and get deleted. Give every chunk a stable id made of the document id and the chunk's position or a hash of its text. When a document changes, delete all its old chunks and insert the new ones in one step, so the index never holds two versions. When a document is deleted or a user's access is removed, remove or re-filter its chunks immediately; stale chunks are how RAG systems leak old prices and old secrets.

## Technical example

A token-window chunker with overlap. Here a "token" is a word, to keep it simple; the project uses a real tokenizer:

```python
def chunk_words(text, size, overlap):
    words = text.split()
    step = size - overlap
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks

text = " ".join(f"w{i}" for i in range(1, 23))      # 22 words
for c in chunk_words(text, size=10, overlap=3):
    print(c)
```

It prints:

```text
w1 w2 w3 w4 w5 w6 w7 w8 w9 w10
w8 w9 w10 w11 w12 w13 w14 w15 w16 w17
w15 w16 w17 w18 w19 w20 w21 w22
```

Splitting a Markdown policy on its headings, and keeping the heading path with each chunk:

```python
doc = """# Lending policy
## Microloans
### Limits
First-time borrowers may borrow up to 500,000 naira.
### Repayment
Repay weekly over 12 to 26 weeks.
## Business loans
Business loans need two guarantors."""

chunks, path = [], []
for line in doc.splitlines():
    if line.startswith("#"):
        level = len(line) - len(line.lstrip("#"))
        path = path[:level - 1] + [line.lstrip("# ")]
    elif line.strip():
        chunks.append((" > ".join(path), line))
for heading, body in chunks:
    print(f"{heading}: {body}")
```

It prints:

```text
Lending policy > Microloans > Limits: First-time borrowers may borrow up to 500,000 naira.
Lending policy > Microloans > Repayment: Repay weekly over 12 to 26 weeks.
Lending policy > Business loans: Business loans need two guarantors.
```

The second chunk alone says "Repay weekly over 12 to 26 weeks". With its heading path, a question about "how long do I have to repay a microloan" now matches it, and the model knows which loan it is about. Exercise 1 builds both chunkers properly, with a size limit and overlap.

## Real-life scenario

An insurance company in Lagos indexes its policy PDFs with fixed 1,000-token chunks and no overlap. Customers ask "is flood damage covered?" The answer is in a table titled "Exclusions", and the chunk boundary falls between the title and the table. The table's chunk does not mention exclusions; the title's chunk contains only the word "Exclusions" and the end of the previous section. The assistant confidently says flood damage is covered, because a different chunk about "water damage from burst pipes" ranks first.

What if they had chunked by headings, kept tables whole with their titles, and prepended the heading path? The chunk would read "Home policy > Exclusions: flood, ..." and would be found first for that question. A chunking choice made once, on day one, decided whether customers got a wrong answer about their insurance.

## Common mistakes

- Choosing a chunk size from a blog post instead of measuring two or three sizes on your own questions.
- Cutting tables, lists and code blocks in the middle.
- Chunks with no heading path or metadata, so they mean nothing on their own.
- Keeping PDF headers, footers and page numbers inside the text.
- Updating a document by adding new chunks without deleting the old ones.
- Forgetting to remove chunks when a document is deleted or access changes.

## Check yourself

1. What goes wrong with chunks that are too small? Too large?
2. Why does overlap help, and what does it cost?
3. What if a chunk says "the fee is 2%" with no context? Name two ways to fix it.
4. A document is updated. Describe the steps that keep the index from holding two versions.

# Project: A Fairer Tokenizer

## The real problem
An organization wants to train a small assistant for Nigeria. Its first tokenizer comes from English text. In the test, the same document needs three times as many tokens in Yoruba as in English. The answers are slower, the context is full after two pages, and the budget no longer adds up. You are asked to build a tokenizer that treats the languages of the users better, to show what it costs the others, and to explain in a report how a tokenizer changes what a model can do.

## What you build
A **public** repository `fair-tokenizer`, or a folder `m3.1-fair-tokenizer/` in your solutions repo.

### Data
Download `data.py` below. It gives you English Wikipedia articles, the Universal Declaration of Human Rights in 11 languages (each in two halves), and 1,000 difficult test strings. Do not commit the downloads.

### Part A: a tokenizer that is fast enough
1. `tokenizer.py`: your BPE from E02 and E03 with chunks and special tokens, `train`, `encode`, `encode_trusted`, `decode`, `save` and `load`. The saved file is plain text or JSON that a person can read.
2. **Correct:** all 1,000 strings survive `decode(encode(s))`, letter by letter. No exceptions.
3. **Repeatable:** two trainings on the same text give the same file.
4. **Fast:** 4,096 tokens from the whole Wikipedia text in **under 3 minutes**. The version from E03 counts everything again after each merge and is far too slow. Remember which chunks contain which pair, and update only what has changed. A test must show that the fast version gives exactly the same merges as the simple one on a small text. Mine needs about 5 seconds.

### Part B: measure the unfairness
1. A tokenizer with 4,096 tokens from English Wikipedia only. Count the tokens of the **second half** of the declaration in all 11 languages. Give characters, bytes, tokens, and the ratio to English.
2. Repeat with 1,024 and 16,384 tokens. Which languages profit from a larger vocabulary, and which do not at all? Why?
3. Name the three causes from lesson 4, and show each with one example from your own output.

### Part C: repair it
1. Train a second tokenizer with 4,096 tokens and the **same amount of text**, in which a part of the English is replaced by the *first* halves for Hausa, Igbo, Yoruba and Pidgin. Decide on the proportions, and explain them.
2. Look at what the pattern does to Yoruba, and repair it.
3. Think about normalization: do you change the text of the users, or not? Give your reasons.

Compare on text that neither tokenizer has seen, the second halves and the last 300,000 characters of Wikipedia (leave them out of the training):

| Tokens | English only | Mine, repaired | Your target |
|---|---|---|---|
| Yoruba | 6,997 | 2,089 | at least 50% fewer than your English-only version |
| Igbo | 4,691 | 1,850 | at least 40% fewer |
| Hausa | 4,624 | 2,335 | at least 35% fewer |
| Pidgin | 3,064 | 2,136 | fewer |
| Wikipedia, end | 91,045 | 97,965 (+8%) | at most 15% more |

4. Be honest about the measurement: the second half of the declaration resembles the first. Find one other text in one of these languages, with its source and licence, and measure again.

### Part D: what the tokenizer does to a model
`REPORT.md`, at most two pages, for readers who have never heard of tokens:
1. **Spelling:** how are ten words cut, among them your own name, your town and a word in your language? Which tasks become hard because of this?
2. **Numbers:** how are prices, dates and phone numbers cut? What would you change?
3. **Cost:** a table for a service with your own mix of languages: price per month, pages that fit into 8,000 tokens, waiting time. Use a real price list, with source and date.
4. **A real model:** repeat the counts of Part B with the tokenizer of one published model, for example from Hugging Face. Does it treat the languages better than yours? I have not measured this one.
5. Your recommendation to the organization, in three sentences.

### Tests
At least 12 meaningful pytest tests, including: the 1,000 strings; fast equals simple; the same training twice; no merge crosses a border between chunks; user text with a signal is refused; saving and loading; an empty text; unknown characters; and a Yoruba word with combining marks stays in one chunk after your repair.

## Out of scope
Training a language model with it (that is Module 3.3), other methods than BPE, and code in C or Rust.

## Hints
- `Counter` over the chunks first: two million words are only about 60,000 different ones.
- A heap for the pair counts helps, but old entries in it are wrong. Check each one when you take it out.
- Python's `\w` does not contain combining marks. `unicodedata.category(c)` tells you which characters are `Mn`.
- If a string does not survive, search for the shortest part of it that fails.

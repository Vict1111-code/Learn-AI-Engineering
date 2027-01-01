---
id: c01
title: What pretraining learns, and from which text
minutes: 60
---

## In plain words

Imagine a child who reads every newspaper, recipe and letter in a huge library and, at every line, tries to guess the next word. To guess well, the child slowly picks up grammar, facts about Lagos and how a recipe is laid out, even though nobody teaches these directly. If half of the library is the same advert copied again and again, the child learns that advert by heart and little else. Remember this: what a model knows comes from the text it reads, so cleaning that text is half of the work.

## Concept

Pretraining is what you did in Module 3.3, at a very large scale: predict the next token, billions of times, on a huge amount of text. Nothing else. No questions and answers, no rules, no facts in a table. And yet a model that does this well enough has to learn grammar, facts, the style of a recipe and the structure of a program, because all of these help to guess the next token.

So what the model knows is decided by **which text** it reads. This is why the teams that train large models spend so much of their effort on data, and less on the model than you might think.

## Deep dive

**Why does guessing teach so much?** Take the sentence "The capital of Nigeria is". To guess the next token well, the model must have stored that it is Abuja. "def add(a, b): return" needs some knowledge of Python. Every kind of knowledge that appears in text lowers the loss somewhere. The loss is one number, but it measures thousands of skills at once.

**Where the text comes from.** Mostly from the web, from regular crawls of public pages. In addition, books, papers, code, encyclopedias and forums. The raw web is mostly unusable: menus, cookie banners, lists of links, spam, and endless copies. The open FineWeb project describes the steps of its pipeline: extract the text from the pages, filter, remove duplicates, and filter again.

**Three kinds of filters:**

1. **Rules.** Too short, too few letters, too many symbols, lines that all end the same way, the wrong language. Cheap, and they remove a lot.
2. **Duplicates.** Exact copies are found with a hash of the normalized text. Near copies (the same article with another date, or another menu around it) are found by comparing sets of word sequences. That is what you build in E03.
3. **Quality.** A small classifier judges which pages look like the text you want, for example educational pages. This is expensive, and it decides the character of the model.

**Why remove duplicates?** A text that appears a thousand times is learned a thousand times. The model learns it by heart, and wastes capacity on it. A study that removed duplicates from common training sets reports that its models repeated memorized training text about ten times less often, and needed fewer steps for the same accuracy. And there is a second reason: if copies of the test text are in the training data, every measurement is too good.

**How clean is your WikiText-2?** I checked. Of 17,034 lines with at least 10 words in the training part, only 17 are extra copies. 3 of 2,080 such lines of the test part also appear in the training part, and only 0.08% of the sequences of 13 words. So your numbers from Module 3.3 are honest. On data from the web, this is rarely so.

**The mixture.** Teams decide how much of each source goes into training: how much code, how much in other languages, how often a high-quality source is repeated. You saw in Module 3.1 what too little Yoruba does to the tokenizer. The same holds for the model: a language that is 0.1% of the text gets 0.1% of the attention.

**Licences and people.** Some text may not be used, and some contains personal data. A good data pipeline keeps a record of where every document came from, so that you can remove it later.

## Technical example

An invented crawl: 900 different pages, and one press release that 100 sites copied, 40 of them with another date.

```python
import hashlib
import random

rng = random.Random(0)
words = "the state market farmers road price rain school water town river money new old said on in of and to".split()

def article():
    return " ".join(rng.choice(words) for _ in range(80))

release = "The ministry announced today that the new bridge over the river will open to traffic next month after two years of work."
pages = [article() for _ in range(900)]
pages += [release] * 60                                      # one press release, copied by 60 sites
pages += [release.replace("today", "on Friday") for _ in range(40)]
rng.shuffle(pages)

def key(text):
    return hashlib.sha256(" ".join(text.lower().split()).encode()).hexdigest()

exact = {key(p) for p in pages}
print(f"{len(pages)} pages, {len(exact)} after exact deduplication")

def shingles(text, n=5):
    w = text.lower().split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}

a, b = shingles(release), shingles(release.replace("today", "on Friday"))
print(f"press release and its copy with another date: Jaccard similarity {len(a & b) / len(a | b):.2f}")
share = (60 + 40) * len(release) / sum(map(len, pages))
print(f"share of all characters that belong to the release: {share:.1%}, from {100 / len(pages):.0%} of the pages")
```

Running it prints:

```text
1000 pages, 902 after exact deduplication
press release and its copy with another date: Jaccard similarity 0.61
share of all characters that belong to the release: 3.2%, from 10% of the pages
```

Exact deduplication finds only one group: the 60 identical copies become one. The 40 copies with another date survive, because one word is different. Their similarity of 0.61 is close to the threshold of 0.7 used in E03. With shingles of 5 words, every changed word breaks five shingles. The last line shows why this matters: a tenth of all pages is one single text.

## Real-life scenario

A company trains a model for legal texts and reports a very good score on a test of contract questions. A month later, a customer sees the model repeat whole paragraphs of a public contract, word for word, including the names of the parties. What if they had searched for the test texts and for long repeated passages in the training data first? The contract was on 400 websites. The model had not understood contracts. It had learned that one by heart, and the test contained questions about it.

## Common mistakes

- Thinking that more text is always better, without looking at it.
- Removing exact copies only.
- Removing duplicates within the training data, but not between training and test data.
- Filtering by rules that remove a language or a dialect by accident, such as "at least 80% English words".
- Not keeping a record of the sources.

## Check yourself

1. Why does a model that only predicts the next token learn facts?
2. Two pages are the same article with different menus around it. Which of the three filters finds them?
3. What if your quality classifier was trained only on pages from one country? What happens to the rest?
4. Your test is 2% inside your training data. Which way does that change the score, and why?

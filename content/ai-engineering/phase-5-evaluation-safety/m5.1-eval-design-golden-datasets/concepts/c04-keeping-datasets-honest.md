---
id: c04
title: "Keeping datasets honest: splits, leakage, versions and privacy"
minutes: 55
---

## In plain words

A teacher who shows the class the exam questions the week before will get perfect marks and learn nothing about who understood. An eval set goes bad the same quiet way: someone tunes the system on the test questions, a test question slips into the examples in the prompt, or an answer goes out of date. Keep a practice set you may look at and a final set you only use to report. Give every version of the set a number, and remove people's private details before anyone shares it. Remember this: a test that has been seen is no longer a test.

## Concept

An eval set loses its value in quiet ways. Someone tunes the prompt until the test cases pass, and the test set has become a training set. A few test questions also appear, slightly reworded, as few-shot examples in the prompt. Labels go stale when the refund policy changes. A dataset copied from production still contains customers' phone numbers. None of these break anything visibly; they just make the numbers lie. This lesson is about the habits that keep a dataset honest.

## Deep dive

**Split dev and test.** Keep at least two sets:

- a **dev set** you look at all the time: you read its failures, tune prompts against it and add cases to it;
- a **test set** you run rarely (before a release, when comparing models) and do not tune against.

If you tune until the test set passes, every number it gives afterwards is optimistic. A useful rule: whenever you look closely at test failures to fix them, move those cases into dev and add fresh cases to test. Project 4 used exactly this: dev questions with answers, test questions without.

**Leakage and contamination.** A test case **leaks** when the system has seen it, or something too close to it, before being tested:

- **Prompt leakage**: a test question (or a near copy) is used as a few-shot example in the system prompt, or its answer sits in the retrieval index as a "FAQ" written from the test set.
- **Fine-tuning leakage**: test cases end up in fine-tuning data (Phase 3).
- **Public benchmark contamination**: public benchmarks may be in a model's pretraining data, so a high score can partly reflect memory. Your own private, recent data is the best defence; it is one reason to build your own evals rather than rely on public leaderboards.

Check for leakage with **near-duplicate detection**: normalise text (lower case, remove punctuation and thousands separators), break it into overlapping word sequences (shingles) and compare sets with Jaccard similarity. Pairs above about 0.8 deserve a look. Exact-match checks miss "How long do refunds take?" against "how long do refunds take??".

**Deduplicate within a set.** Logs are full of near-identical questions. Ten copies of "where is my order" make that question count ten times in your average. Deduplicate, or keep the copies deliberately and say so (they reflect real frequency), but decide on purpose.

**Version everything.** A result means nothing without knowing which dataset produced it. Give each dataset a version (a date, a content hash, a git tag), store it with the code, and record the version with every eval result. When you change a label or add cases, bump the version, and when you compare two systems, compare them on the **same** version.

**Keep labels current.** When the business changes (a new refund window, a new delivery city), cases that depended on the old rule are now wrong. Tag each case with the documents or rules it depends on, so you can find the affected cases when a rule changes. Review a sample of old labels regularly.

**Refresh from production.** The world moves: new products, new phrasing, new failure modes. Add a sample of recent production traffic to dev regularly, and fold confirmed production failures (from error analysis and user reports) into both sets.

**Privacy.** Production logs contain personal data. Before cases enter a dataset that many people read and that lives for years:

- remove or replace names, phone numbers, emails, addresses, account and card numbers (consistent fake values keep the cases realistic);
- keep only what the eval needs;
- follow your company's rules on consent and retention, and Nigeria's data protection law (the NDPA) or the GDPR where they apply;
- restrict access to raw logs; let most people work with the redacted dataset.

## Technical example

Finding test cases that are near copies of dev cases, with and without normalising numbers:

```python
import re

def shingles(text, k=3, fix_numbers=True):
    text = text.lower()
    if fix_numbers:
        text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    words = re.findall(r"[a-z0-9]+", text)
    return {tuple(words[i:i + k]) for i in range(max(1, len(words) - k + 1))}

def jaccard(a, b, **kw):
    x, y = shingles(a, **kw), shingles(b, **kw)
    return len(x & y) / len(x | y)

dev = ["How long does a refund take to reach my card?", "Can I return an opened kettle?",
       "Is delivery free above 50000 naira?"]
test = ["how long does a refund take to reach my card??", "What is the warranty on furniture?",
        "Is delivery free above 50,000 naira?"]

for t in test:
    raw = max(jaccard(t, d, fix_numbers=False) for d in dev)
    fixed = max(jaccard(t, d) for d in dev)
    flag = "LEAK?" if fixed >= 0.8 else ""
    print(f"{raw:.2f} {fixed:.2f} {flag:5} {t}")
```

It prints:

```text
1.00 1.00 LEAK? how long does a refund take to reach my card??
0.00 0.00       What is the warranty on furniture?
0.29 1.00 LEAK? Is delivery free above 50,000 naira?
```

Without normalising "50,000" the third leak looks like a different question. Normalise before you compare.

## Real-life scenario

A team reports that a new prompt raised accuracy from 81% to 93% on its test set. A reviewer asks where the prompt's eight few-shot examples came from. They were copied from the test set's hardest cases "because they were good examples". Removing those eight cases from the test set, the improvement is 81% to 84%, which is still real but a quarter of what was claimed.

The team adds a leakage check to its eval script: every few-shot example and every FAQ entry in the index is compared with the test set before each run, and any pair above 0.8 fails the run.

**What if** the check had existed from the start? The prompt would still have improved, and the team would have reported 84% and been believed.

## Common mistakes

- One dataset used for tuning and for the final number.
- Few-shot examples or FAQ entries copied from the test set.
- Exact-match deduplication only.
- Results with no dataset version.
- Raw production logs, with personal data, shared as an eval set.

## Check yourself

1. What is the difference between the dev set and the test set, and what should you do with test cases you studied closely?
2. Name three ways a test case can leak into the system.
3. Why normalise text before comparing for near duplicates?
4. What should be recorded with every eval result so it can be compared later?

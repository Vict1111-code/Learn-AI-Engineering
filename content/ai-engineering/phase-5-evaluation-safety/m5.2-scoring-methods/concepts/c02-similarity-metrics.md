---
id: c02
title: Similarity metrics and their limits
minutes: 40
---

## In plain words

Two recipes can share almost every word and still give different dishes, because one says "add salt" and the other says "do not add salt". Similarity scores count shared words between an answer and a model answer, so they would call those two recipes almost the same. They are cheap and useful when wording really matters, such as a translation. They are poor at telling you whether an answer is right. Remember this: similar words do not mean the same meaning.

## Concept

Before model judges, the standard way to score generated text was to compare it with a **reference** written by a person. Machine translation used **BLEU** (how many of the output's word sequences appear in the reference); summarisation used **ROUGE** (how many of the reference's word sequences appear in the output). Later came **embedding similarity**: embed both texts (Module 4.2) and take the cosine.

These metrics are cheap and repeatable, and you will still see them in papers and dashboards. But they measure **how similar the words are**, not **whether the answer is right**. Two sentences can share most words and mean opposite things, and two correct answers can share almost none. Know what they measure so you use them only where similarity is what you care about.

## Deep dive

**N-gram overlap.** An n-gram is a run of n words. ROUGE-1 counts single words, ROUGE-2 counts pairs, ROUGE-L uses the longest common subsequence. BLEU combines 1- to 4-gram precision and penalises outputs shorter than the reference. Both reward copying the reference's wording.

**Three ways overlap misleads.**

- **Negation and numbers.** "Refunds are possible within 30 days" and "Refunds are not possible within 30 days" overlap almost completely. "7 to 10 days" and "3 to 5 days" differ by two tokens out of many.
- **Paraphrase.** "We can't take returns after a month" is correct against "Returns are accepted for 30 days" and shares almost no words.
- **Length.** Long answers contain more of the reference's words by chance, so recall-based scores rise with padding.

**Embedding similarity has the same blind spot.** Embeddings capture topic well, so an answer about refunds will be close to any reference about refunds, right or wrong. The cosine between "refunds take 7 days" and "refunds take 30 days" is usually above 0.9. Embedding similarity is useful for *grouping* outputs or finding near duplicates (Module 5.1), not for grading correctness.

**When similarity is the right score.** When the output should match a fixed form: a translation of a short fixed string, a template-filled message, a code formatter's output, a field that should copy text from the source exactly. Also as a cheap **regression alarm**: if today's answers to the golden set suddenly have much lower similarity to yesterday's approved answers, something changed and a person should look.

**Reference-based judging is the upgrade.** Instead of counting words, give a model judge the reference and ask "does the output state the same facts as the reference, with no contradictions?" (lesson 3). That keeps the benefit of a reference (the judge knows the right answer) while understanding negation and paraphrase.

## Technical example

ROUGE-1 recall and a simple bag-of-words cosine on four answers to one question:

```python
import math
from collections import Counter

reference = "returns are accepted for 30 days after delivery"
answers = {
    "correct paraphrase": "you can send it back within a month of delivery",
    "negated": "returns are not accepted for 30 days after delivery",
    "wrong number": "returns are accepted for 7 days after delivery",
    "padded correct": "thank you for asking we love our customers returns are accepted for 30 days after delivery always",
}

def rouge1_recall(out, ref):
    o, r = Counter(out.split()), Counter(ref.split())
    return sum(min(o[w], r[w]) for w in r) / sum(r.values())

def cosine(a, b):
    x, y = Counter(a.split()), Counter(b.split())
    dot = sum(x[w] * y[w] for w in x)
    return dot / (math.sqrt(sum(v * v for v in x.values())) * math.sqrt(sum(v * v for v in y.values())))

for name, text in answers.items():
    print(f"{name:18} rouge1={rouge1_recall(text, reference):.2f} cosine={cosine(text, reference):.2f}")
```

It prints:

```text
correct paraphrase rouge1=0.12 cosine=0.11
negated            rouge1=1.00 cosine=0.94
wrong number       rouge1=0.88 cosine=0.87
padded correct     rouge1=1.00 cosine=0.73
```

The negated and wrong-number answers score almost as high as the correct ones, and the correct paraphrase scores lowest. Any threshold that passes the paraphrase also passes the two wrong answers.

## Real-life scenario

A team tracked ROUGE-L between their summariser's output and editor-written summaries. A prompt change raised ROUGE-L by four points and was shipped. A week later the editors complained: the new prompt made summaries copy whole sentences from the article, including quotes taken out of context. ROUGE rewarded copying; it had no idea whether the summary was faithful or readable.

**What if** they had kept ROUGE but added a faithfulness judge and 30 human reviews per release? The ROUGE gain would have shown up alongside a drop in the judge's faithfulness score and in the reviewers' ratings, and the change would not have shipped.

## Common mistakes

- Treating a high BLEU, ROUGE or cosine score as "the answer is correct".
- Using embedding similarity to grade factual answers.
- Not noticing that recall-based scores rise with longer outputs.
- Dropping a reference altogether, when giving it to a judge would make the judge more accurate.

## Check yourself

1. Why does "refunds are not possible" score high against "refunds are possible"?
2. Give one task where a similarity metric is the right score.
3. Why is embedding similarity useful for finding near-duplicate test cases but not for grading?
4. How does a reference-based judge fix the problems of overlap scores?

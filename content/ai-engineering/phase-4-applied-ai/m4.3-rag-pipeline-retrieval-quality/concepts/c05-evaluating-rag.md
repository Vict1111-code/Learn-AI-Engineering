---
id: c05
title: "Evaluating RAG: measure retrieval and generation separately"
minutes: 70
---

## In plain words

When a restaurant gets a bad review, the owner asks two questions: did the kitchen get the right ingredients, and did the cook use them well? Measuring a RAG system is the same. First check that the right passages were found, then check that the answer used them faithfully and refused when it should. Tasting one plate and saying "seems fine" tells you nothing; you test a fixed menu of questions after every change. **Remember: measure finding and answering separately, on the same test questions every time.**

## Concept

"The answers look good" is not an evaluation. A RAG system has two parts that fail in different ways, so you measure them separately:

- **Retrieval**: did the right passages reach the prompt? You already have the tools: recall@k, MRR and nDCG on a golden set (Module 4.2).
- **Generation**: given those passages, is the answer **correct**, **supported** by the passages (faithful), **relevant** to the question, and does it **refuse** when it should?

Measuring them separately tells you where to work. If retrieval recall is 0.6, no prompt change will help; fix chunking and search. If recall is 0.95 and answers are still wrong, look at the prompt, the passage order or the model.

## Deep dive

**A golden question set for RAG.** Like the search golden set, but each row has a question, the passages (or documents) that contain the answer, a **reference answer** written by someone who knows the domain, and a type: answerable, unanswerable (the documents do not say), or tricky (needs two passages, uses an abbreviation, follows up on earlier context). Fifty to two hundred rows is a strong start. Include the **unanswerable** ones on purpose; they test refusing, which users never report as a bug until it hurts them.

**Retrieval metrics, in RAG words.** Some tools use different names for the same ideas:

- **Context recall**: did the passages sent to the model contain what the reference answer needs? (Recall@k over the passages you actually sent, after reranking and budget.)
- **Context precision**: how much of what you sent was relevant, and was the relevant part near the top?

**Generation metrics.**

- **Correctness**: does the answer agree with the reference answer? Exact match works for short facts (a number, a date); for longer answers you need a judge.
- **Faithfulness (groundedness)**: is every claim in the answer supported by the passages that were sent? An answer can be correct and unfaithful (the model knew it from training, not from your documents) or faithful and incorrect (the passage itself was outdated). In RAG you want faithful first: it is what makes the system controllable.
- **Answer relevance**: does it answer *this* question, or something nearby?
- **Refusal accuracy**: on unanswerable questions, does it refuse? On answerable ones, does it avoid refusing?
- **Citation accuracy**: do the citations point to passages that actually support the sentence?

**Who judges?** Three options, often combined:

1. **Code**: exact match, number match, "contains the order id", citation format and range checks (lesson 4), refusal sentence present. Cheap, fast, perfectly repeatable. Use it wherever you can.
2. **A model as judge**: a prompt that receives the question, the passages, the answer and a clear rubric ("List each claim in the answer. For each, say whether the sources support it.") and returns structured output. Scalable and useful, but judges have biases (they favour long answers, and their own style), so check the judge against people on a sample. Module 5.2 covers judges in depth. Libraries such as Ragas package common RAG metrics this way.
3. **People**: the gold standard and the slowest. Use them to build the golden set, to calibrate the judge, and to review a sample of real traffic every week.

**Make it a habit.** Store each run's configuration and scores (chunk size, top-k, reranker on or off, prompt version, model) as one line, like your search runs in the Module 4.2 project. Every change runs the same set. A change that raises one number and lowers another (more recall, more unfaithful answers) is a decision for a person, made with the numbers in front of them.

**Production signals.** Offline sets do not see everything. Log in production: the query, the rewritten query, retrieved ids and scores, the answer, citations, latency, cost, and user feedback (thumbs, "this did not help", escalations to a human). Low retrieval scores and refusals are a free list of missing documents. Module 5.4 covers observability.

## Technical example

A crude faithfulness check by word overlap: for each answer sentence, what share of its content words appears in the passage it cites? Real systems use a judge model; this shows the idea, and catches the worst cases cheaply:

```python
import re

STOP = {"the", "a", "an", "to", "of", "and", "or", "is", "are", "can", "be", "in", "for", "it", "your", "you", "up"}

def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

sources = {1: "Bank refunds can take up to 10 working days.",
           2: "Card refunds usually arrive within 5 working days."}
answer = [("Bank refunds can take up to 10 working days.", 1),
          ("Card refunds arrive within 5 working days.", 2),
          ("Refunds are free for premium members.", 2)]

for sentence, cited in answer:
    w = words(sentence)
    support = len(w & words(sources[cited])) / len(w)
    print(f"{support:.2f}", "ok " if support >= 0.6 else "LOW", sentence)
```

It prints:

```text
1.00 ok  Bank refunds can take up to 10 working days.
1.00 ok  Card refunds arrive within 5 working days.
0.25 LOW Refunds are free for premium members.
```

The third sentence is not in any source: the model added it. Word overlap is easy to fool (a sentence can reuse the source's words and reverse their meaning), which is why it is a first filter, not a final judge. Exercise 4 combines it with retrieval metrics and refusal checks into one report.

## Real-life scenario

A legal-tech startup in Accra tunes its RAG assistant for months by reading answers and saying "better" or "worse". A new team member builds a 150-question golden set with the firm's lawyers, 30 of them unanswerable. First result: retrieval recall 0.92, correctness 0.81, faithfulness 0.70, and refusal on unanswerable questions only 0.40. The model was answering 60% of the unanswerable questions from general legal knowledge, often from the wrong country's law. Two weeks of work on the prompt and a code-level refusal for low retrieval scores raise refusal accuracy to 0.93 without lowering correctness.

What if they had kept judging by eye? The unanswerable questions were exactly the ones nobody tested, because nobody thinks to ask a system about what is not in its documents, and those were the answers most likely to mislead a client.

## Common mistakes

- Evaluating only the final answers, so you cannot tell retrieval failures from generation failures.
- A golden set with no unanswerable questions.
- Treating "correct" as enough, when the answer was not supported by the passages.
- Trusting a model judge without checking it against people on a sample.
- Changing several things at once, so you cannot tell which one helped.
- No production logging of retrieved passages, so real failures cannot be analysed.

## Check yourself

1. Why measure retrieval and generation separately? Give an example of what each number tells you to fix.
2. What is the difference between a correct answer and a faithful one? Give an example of each without the other.
3. What if your system never refuses? Which part of your golden set reveals it?
4. Which checks can be done in code, without a model judge?

---
id: c01
title: "How to read a paper in three passes"
minutes: 45
---

## In plain words

Nobody reads a newspaper from the first word to the last. You read the headlines, then the articles that matter to you, and only a few of those line by line. A research paper is read the same way, in passes: first the title, abstract and figures to see what it claims, then the main parts to see how, and only for the papers you really need, every detail. After each pass you stop and ask whether you know enough. Remember: read in passes, and stop as soon as you can say the problem, the idea, the evidence and the weak point.

## Concept

A research paper is not a textbook chapter. It is an argument: here is a problem, here is our idea, here is the evidence that it works. Reading one from the first word to the last is slow and often confusing. Engineers who read many papers read each one several times, a little deeper each pass, and stop as soon as they have what they need. For each of the seven papers in this unit, you need four answers: the **problem**, the **idea**, the **evidence**, and the **limitation**.

## Deep dive

**Pass 1: ten minutes, the map.** Read the title, the abstract, the introduction's last paragraph (where most papers list their contributions), the headings, the figures and tables with their captions, and the conclusion. Skip every equation. After this pass you should be able to say in two sentences what the paper claims. Write those two sentences down now, before they change.

**Pass 2: one hour, the argument.** Read the method and the experiments properly. Now you look for:

- **The problem.** What did not work before, and why did it matter? Usually in the first page. "Recurrent models are slow to train because each step waits for the last" is a problem. "We study attention" is not.
- **The idea.** The one change at the centre of the paper. Try to say it in one sentence that someone from Module 3.2 would understand.
- **The evidence.** Which experiment would convince a sceptic? Find the table or figure, the baseline it compares with, and the numbers.
- **The limitation.** What the paper does not show. Look at the discussion, the "limitations" section if there is one, and above all at what the experiments leave out: other tasks, other sizes, other languages, how many runs.

**Pass 3: only if you need it, the details.** Re-derive an equation, rebuild a number, read the appendix. You did a small third pass in E01 and E02 of this unit. For most papers in your career, pass 2 is enough.

**Where the answers live.**

| Question | Look first in |
|---|---|
| problem | abstract, first page |
| idea | method section, the main figure |
| evidence | the main table, its baseline |
| limitation | discussion, appendix, what is missing |

**Practical habits.**

- Use the arXiv page and note the version. Papers change: the PagedAttention numbers you read in Module 3.6 come from the version you can open today.
- Read the abstract last, too. After pass 2, check whether it promises more than the tables show.
- Keep one file per paper in your notes folder from the first minute. The project checks the form of these files.
- When you are stuck on a sentence for more than five minutes, mark it and move on. Pass 2 is about the argument, not every line.

**You already know these papers.** You built attention (Module 3.2), counted FLOPs and read scaling plots (Module 3.4), trained with preferences (Module 3.5), and wrote a KV cache (Module 3.6). Reading the original papers now shows you what their authors knew, what they guessed, and what came later.

## Technical example

Pass 1 of the chain-of-thought paper, written in five minutes from the abstract and the first figures:

```text
Claim: asking a large model to write out its steps before the answer improves math word problems a lot.
Main evidence: GSM8K, PaLM 540B with eight worked examples in the prompt.
Question for pass 2: does it work for small models too? How large is the noise?
```

Pass 2 answers that question with appendix table 2, which you turn into numbers in E03: for models of about 10 billion parameters or less, writing out steps usually made the answers worse.

## Real-life scenario

A team lead asks you on Monday: "Should we use the new speculative decoding feature in our serving engine?" You have one afternoon. What if you tried to read the paper from beginning to end? You might still be in the proofs at five o'clock. Instead, pass 1 gives you the claim (2 to 3 times faster, with exactly the same outputs). Pass 2 gives you the main table: the speed-up depends on how often a small model's guesses are accepted, and the authors measured it on one model family, one request at a time, on a single TPU. Your answer at five is: "Promising, the outputs do not change, but measure it on our model and our traffic first."

## Common mistakes

- Reading the whole paper in order on the first try.
- Copying the abstract into your notes instead of writing what you understood.
- Noting the result without the baseline it was compared with.
- Calling something a limitation because you did not like it, instead of pointing to what the experiments do not cover.
- Skipping the appendix when the main claim depends on it.

## Check yourself

1. What do you read in pass 1, and what do you write down after it?
2. Where in a paper do you usually find the problem, and where the evidence?
3. What if the abstract claims more than the main table shows? What goes into your summary?
4. For which of the seven papers will you need a third pass, and why?

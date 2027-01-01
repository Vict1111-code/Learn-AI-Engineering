---
id: c01
title: "What context engineering is: the context window as a budget"
minutes: 50
---

## In plain words

Imagine briefing a new colleague who has never met your customer and will forget everything tomorrow. You have five minutes and one sheet of paper. You would not photocopy the whole filing cabinet onto it; you would pick the few facts that matter for today's job, in an order that makes sense. The model's context is that sheet of paper, and context engineering is choosing what goes on it each time. The one thing to remember: the model knows only what is on the sheet, so more is not better, the right things are better.

## Concept

Everything a model knows about your task at the moment it answers is in its **context**: the system prompt, the tool definitions, the retrieved documents, the conversation so far, any images, and the latest message. The model has no other memory of your user, your company or the last hour. **Context engineering** is the work of deciding what goes into that window on each call, in what form and in what order, so the model has what it needs and as little else as possible.

Prompt engineering asks "how do I word the instruction?" Context engineering asks the bigger question: "of everything I could send, what should this call see?" It matters more as systems grow. A chatbot sends one prompt and one question. An agent on its fortieth step has tool results, notes, retrieved pages and a long history competing for the same space.

## Deep dive

**Bigger windows did not remove the problem.** Models now accept hundreds of thousands, sometimes a million, tokens. But three costs grow with every token you send:

1. **Money and time.** You pay for every input token on every call, and long prompts take longer to process before the first output token appears. An agent that resends 80,000 tokens on each of 30 steps has sent 2.4 million tokens for one task.
2. **Attention.** Models do not use all of a long context equally well. The research paper "Lost in the Middle" (Liu and others, 2023) showed that models found a fact more reliably when it was near the start or the end of a long input than in the middle. Anthropic's engineering guide on context engineering calls the general effect **context rot**: as the window fills, recall gets less reliable, so context is "a finite resource with diminishing returns", spent from an **attention budget**.
3. **Distraction and conflict.** Irrelevant or outdated text does not just sit there. An old instruction, a document about the wrong product or a stale tool result can pull the answer the wrong way. Module 4.3 showed one kind: a planted instruction inside a retrieved document.

So the goal, in Anthropic's words, is "the smallest set of high-signal tokens" that gets the job done.

**What competes for the window.** Most calls carry some of these, and each has its own lever:

- **System prompt**: instructions and rules. Write it at the "right altitude": specific enough to guide, without a brittle list of if-then rules. Start short and add only what testing shows is missing.
- **Tool definitions**: every tool's description and schema is sent on every call. A small set of clear tools beats forty overlapping ones (Module 4.4).
- **Examples**: a few varied, typical examples teach more than a long list of edge cases.
- **Retrieved knowledge**: the passages from Module 4.3. Fewer, better passages beat many weak ones.
- **Conversation history and tool results**: these grow without limit unless you manage them (lesson 3).
- **Memory and notes**: what the system saved about the user or the task (Module 4.5).
- **Images, documents and audio**: often the largest items of all (lessons 4 and 5).

**Think in a budget.** Decide up front how many tokens each kind of content may use for a given call, and what is dropped first when the total is too big. A rule like "system and tools always; the latest message always; up to 6,000 tokens of retrieved passages; history fills what is left, newest first" turns a vague worry into code you can test (exercise 1).

**Measure, don't guess.** Count tokens with your provider's tokenizer or token-counting endpoint, and log the size of each part on every call. A rough rule for English text is about four characters per token, which is fine for planning but not for billing.

## Technical example

How the cost of one agent run grows when the history is resent on every step, and how much a budget saves:

```python
system, tools, per_step = 1_500, 2_500, 1_200    # tokens: fixed parts, and what each step adds

def total_input(steps, history_cap=None):
    total, history = 0, 0
    for _ in range(steps):
        sent_history = history if history_cap is None else min(history, history_cap)
        total += system + tools + sent_history
        history += per_step
    return total

full = total_input(30)
capped = total_input(30, history_cap=8_000)
print(f"resend everything: {full:,} input tokens")
print(f"history capped at 8,000: {capped:,} input tokens ({1 - capped / full:.0%} fewer)")
```

It prints:

```text
resend everything: 642,000 input tokens
history capped at 8,000: 329,200 input tokens (49% fewer)
```

The cap is only safe if what was dropped is either not needed or kept in a shorter form, such as notes or a summary. That is lesson 3.

## Real-life scenario

A support agent works well in testing, where conversations are short. In production, some chats run for an hour. Customers complain that late in a long chat the agent "forgets" what it was told at the start, such as the order number, and its replies slow down. The logs show prompts of 90,000 tokens, most of it old tool results: full order records fetched again and again.

The team caps the history, replaces old tool results with one-line summaries, and keeps a short "facts so far" note (order number, customer's issue, what was promised) near the top of every prompt. Prompts drop to about 12,000 tokens, replies are faster, and the order number is never lost.

**What if** they had moved to a model with a bigger window instead? The prompts would have fitted, the bill would have grown, and the order number would still have been buried in the middle of 90,000 tokens.

## Common mistakes

- Treating the context limit as a target. Fitting is not the same as helping.
- Sending every tool to every call "just in case".
- Keeping full tool results forever. Most are needed once.
- Guessing token counts. Measure each part, and log it.
- Putting the one fact that matters in the middle of a long block.

## Check yourself

1. What does context engineering decide that prompt engineering does not?
2. Name three costs of a long context, even when it fits.
3. What does "Lost in the Middle" suggest about where to place the most important information?
4. Write a one-line budget rule for an assistant that answers questions from documents.

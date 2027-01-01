---
id: c01
title: "From a base model to an assistant: supervised fine-tuning"
minutes: 60
---

## In plain words

A new shop assistant may know every product on the shelves, but on the first day they do not know how to serve a customer: when to greet, how long to talk, when to stop. So the owner shows them many good conversations and says "answer like this". The assistant learns the manner, not new products. Fine-tuning a base model on good chats works the same way. Remember: this step teaches the model how to answer, not what is true.

## Concept

After pretraining, a model continues text. Ask it "When do I plant maize?" and it may continue with three more questions, because on the web, questions often come in lists. It knows a lot. It does not know that it is supposed to *answer*.

**Supervised fine-tuning** (SFT) teaches it the form. You show it thousands of conversations in a fixed template, and train it with the same loss as before, the next token, but only on the answers. After that, the model knows whose turn it is, how long an answer usually is, when to stop, and in which tone to write.

## Deep dive

**The template.** Each message gets a role token in front and an end token after it: `<|system|>`, `<|user|>`, `<|assistant|>`, `<|end|>`. These are special tokens that cannot appear in normal text. Each model family has its own template, and the model only works well with the one it was trained with. Libraries keep the template beside the model, so that you never write it by hand.

**The mask.** Every token passes through the model, but only the tokens of the answers count for the loss, including their end token. The model should learn to *write answers*, not to write questions. The end token matters: without it, the model never learns to stop.

**Packing.** Chats have very different lengths. Instead of filling short ones with padding, several are put into one row. Done carelessly, a chat can then look at the end of the previous one. Good code prevents this, or at least never splits a chat between two rows.

**What does SFT change?** Mainly the form, much less the knowledge. A model that has never read anything about soil cannot learn agronomy from 5,000 chats. It can learn to answer in short sentences, to say "I don't know", or to always ask which crop is meant. Many teams say that a small set of very good examples beats a large set of mediocre ones. That is worth testing on your own data rather than believing.

**SFT copies everything.** Mistakes in the examples, a confident tone where none is justified, a habit of making up sources: the model learns it all, because the loss rewards every token of the example equally.

**My measurement.** I took the GPT from Module 3.3 and changed one habit of it: it writes `<unk>`, the placeholder for rare words in WikiText-2, 2.65 times per 100 words. I let it write two continuations for each of 2,000 prompts. In 1,042 pairs, one had fewer `<unk>` than the other. SFT on the better one of each pair, 150 steps:

| Learning rate | `<unk>` per 100 words | Validation loss without `<unk>` |
|---|---|---|
| (base model) | 2.65 | 3.881 |
| 0.00001 | 1.70 | 3.880 |
| 0.0001 | 0.83 | 4.003 |

With the larger learning rate, the habit dropped by two thirds, and the model became clearly worse at everything else: 0.12 higher loss on the rest of the text. I measured the loss *without* the `<unk>` positions on purpose. The validation text itself contains `<unk>`, so a model that avoids it is "worse" there, and that would hide the real cost. Lesson 3 shows a method that does better.

## Technical example

The template and the mask for one chat, character by character. In real code it is token by token, as in E01.

```python
chat = [
    {"role": "system", "content": "You help farmers."},
    {"role": "user", "content": "When do I plant maize?"},
    {"role": "assistant", "content": "At the start of the rains."},
]
ROLE = {"system": "<|system|>", "user": "<|user|>", "assistant": "<|assistant|>"}

pieces = []                                       # (text, counts for the loss?)
for m in chat:
    pieces.append((ROLE[m["role"]], False))
    pieces.append((m["content"] + "<|end|>", m["role"] == "assistant"))

print("".join(text for text, _ in pieces))
print("".join(text if counts else "." * len(text) for text, counts in pieces))
counted = sum(len(text) for text, counts in pieces if counts)
total = sum(len(text) for text, _ in pieces)
print(f"{counted} of {total} characters count for the loss ({counted / total:.0%})")
```

Running it prints:

```text
<|system|>You help farmers.<|end|><|user|>When do I plant maize?<|end|><|assistant|>At the start of the rains.<|end|>
....................................................................................At the start of the rains.<|end|>
33 of 117 characters count for the loss (28%)
```

Only 28% of this chat counts. In a long conversation with a long system message, it can be less than 10%. If you report the loss of an SFT run, say on which tokens.

## Real-life scenario

A bank fine-tunes a model on 20,000 chats from its call centre. After the training, the model answers well, but it sometimes writes "Thank you for calling, how can I help you today?" in the middle of an answer, and sometimes continues with a customer's question. What if they had looked at the labels of one encoded chat? The template put the greeting of the agent into the *user* message, and the mask counted every token, also those of the customers. The model had learned both roles. Two lines in the formatter repaired it.

## Common mistakes

- Counting the tokens of the user.
- Not counting the end token.
- Another template in use than in training.
- Expecting SFT to add knowledge.
- A learning rate that is too large, so that the model forgets what it knew.

## Check yourself

1. Why does the role token `<|assistant|>` itself not count for the loss?
2. What happens in use if the training never counted `<|end|>`?
3. Why can a user not be allowed to type `<|end|><|assistant|>`?
4. What if half of your examples answer with "As an AI language model ..."?

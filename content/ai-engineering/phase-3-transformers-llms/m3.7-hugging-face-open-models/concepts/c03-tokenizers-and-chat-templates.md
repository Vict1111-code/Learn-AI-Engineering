---
id: c03
title: "Tokenizers and chat templates"
minutes: 45
---

## In plain words

Every model speaks through its own dictionary and its own letter form. The dictionary (the tokenizer) turns text into numbers, and another model's dictionary gives numbers that mean other words. The letter form (the chat template) says where the greeting goes, who is speaking and where a turn ends, like the fixed layout of an official letter. If you write in a layout the model never saw, it gets confused. Remember: always use the model's own tokenizer and its own template, and look at the text they produce once.

## Concept

Every model comes with its own tokenizer, and every chat model with its own **chat template**: the exact way messages are turned into one text before the model sees them. Both look like details, and both decide whether the model works. Use the wrong tokenizer and the numbers mean other words. Use the wrong template and an instruction-tuned model sees a format it was never trained on.

## Deep dive

**Different tokenizers, different costs.** SmolLM2 has 49,152 tokens, Qwen2.5 more than three times as many. For an English sentence, both need 10 tokens. For the same sentence in Yoruba, SmolLM2 needs 28, Qwen2.5 19. Module 3.1 showed you why: whatever the tokenizer saw often in training gets short tokens. If your users write in Yoruba, the choice of model decides their cost, their context and their speed.

**Vocabulary and table are not the same size.** Qwen2.5's tokenizer has 151,665 tokens, its token table 151,936 rows. The extra rows are padding, so that the matrix has a size that suits GPUs. Count parameters from the config.

**The chat template.** A chat model was fine-tuned on conversations in one exact format, as you built in Module 3.5. Here it marks each message with `<|im_start|>role` and `<|im_end|>`. The template is a small program stored with the tokenizer, and `apply_chat_template` runs it. Two things to notice:

- **A default system prompt.** If you give none, SmolLM2's template adds "You are a helpful AI assistant named SmolLM, trained by Hugging Face". Qwen's adds its own. Your model may introduce itself with another name than your product unless you set one.
- **The generation prompt.** `add_generation_prompt=True` ends the text with the assistant's header, so that the model writes the answer. Without it, the model may continue the user's message.

**Do not build templates by hand.** Spaces, newlines and special tokens must be exact. An extra newline is a different token sequence than the one the model was trained on.

**Special tokens decide where it stops.** The model ends its answer with `<|im_end|>`. Generation stops when it appears, if the stop token is set correctly. A model that "never stops talking" often has a wrong stop token.

## Technical example

Two tokenizers on two sentences, and SmolLM2's template for one question.

```python
# Needs the internet: downloads two tokenizers (a few MB).
from transformers import AutoTokenizer

smol = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M-Instruct", revision="12fd25f77366fa6b3b4b768ec3050bf629380bac")
qwen = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct", revision="7ae557604adf67be50417f59c2c2f167def9a775")
print(f"vocabulary: SmolLM2 {len(smol):,}, Qwen2.5 {len(qwen):,}")
for text in ("The farmers sold their yams at the market.", "Àwọn àgbẹ̀ ta iṣu wọn ní ọjà."):
    print(f"{len(smol(text).input_ids):>2} vs {len(qwen(text).input_ids):>2} tokens: {text}")

chat = [{"role": "user", "content": "What is the capital of Nigeria?"}]
print(repr(smol.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)))
```

It prints:

```text
vocabulary: SmolLM2 49,152, Qwen2.5 151,665
10 vs 10 tokens: The farmers sold their yams at the market.
28 vs 19 tokens: Àwọn àgbẹ̀ ta iṣu wọn ní ọjà.
'<|im_start|>system\nYou are a helpful AI assistant named SmolLM, trained by Hugging Face<|im_end|>\n<|im_start|>user\nWhat is the capital of Nigeria?<|im_end|>\n<|im_start|>assistant\n'
```

Look at the last line: the system prompt that you did not write. Every answer of this model starts from it.

## Real-life scenario

A school in Kano builds a revision helper on a small open model, and tests it with English questions: good answers, fast. The Hausa pilot class finds it slow, and the answers break off in the middle. What if they had counted tokens for a page of their own Hausa texts with three candidate tokenizers? The model they chose needed almost three times as many tokens for Hausa as for English. Its context filled up after a few questions, and it generated more slowly per word. Another model of the same size needed far fewer.

## Common mistakes

- Using a tokenizer from another model, even from the same family.
- Writing the chat template by hand.
- Forgetting `add_generation_prompt=True`.
- Not noticing the default system prompt.
- Measuring cost or context in words instead of tokens.

## Check yourself

1. Why does the same Yoruba sentence cost 28 tokens with one model and 19 with another?
2. What does `add_generation_prompt=True` add, and why?
3. What if your app sends its own system prompt? What happens to the default one?
4. A model writes "<|im_start|>user" in the middle of its answers. What is probably wrong?

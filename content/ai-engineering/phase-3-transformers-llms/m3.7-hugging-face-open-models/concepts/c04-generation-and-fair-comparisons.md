---
id: c04
title: "Generation settings, and comparing models fairly"
minutes: 60
---

## In plain words

Imagine judging two jollof rice cooks at a competition. It is only fair if both get the same rice, the same pot, the same fire and the same time, and if you taste more than one spoonful each. Comparing two models is the same: the same questions, the same settings, the same seeds, and enough questions that one lucky answer does not decide. Remember: change only the model, write every setting down, and ask whether the difference could be luck.

## Concept

`model.generate` runs the loop you wrote in Module 3.6: prefill, decode, KV cache, sampler. Its many settings are the same dials as in your E01 there. Two things make it tricky in practice. First, a model can bring its own default settings. Second, comparing two models needs more care than asking both a few questions and counting.

## Deep dive

**The same seed, different settings.** On one prompt, SmolLM2-135M writes with greedy decoding: "I was very lonely. I was very sad. I was very sad". With temperature 0.7: a girl named Charlotte in a village of farmers. With temperature 1.5: words that do not exist. You know these patterns from Module 3.6. Here they come from a model trained on 11 trillion tokens, so this is not a small-model problem.

**Hidden defaults.** `generation_config.json` can set sampling on. Qwen2.5-0.5B-Instruct's file sets `do_sample` to true, with temperature 0.7, top-p 0.8, top-k 20 and a repetition penalty of 1.1. So `model.generate(input)` without settings samples, and gives a different answer each time. In my comparison below, I first turned sampling off but left the repetition penalty. With it, Qwen answered 4 questions right. With it set to 1.0, like SmolLM2, Qwen answered 5. One invisible setting changed the result of a comparison by 10 points. Always print the generation settings you actually use, and set them explicitly.

**My comparison.** Both instruction-tuned models, 10 questions with answers that a program can check, greedy decoding, 48 new tokens at most, on two CPU cores:

| | SmolLM2-135M-Instruct | Qwen2.5-0.5B-Instruct |
|---|---|---|
| parameters | 134.5 million | 494.0 million |
| right, in the requested format | 1 | 5 |
| right, anywhere in the answer | 3 | 5 |
| tokens per second (float32) | 21.5 | 7.9 |

Some answers are instructive. Qwen gave "Istanbul" as the capital of Nigeria, and "Red, Yellow" for its flag. SmolLM2 said a leap year has 29 days. And SmolLM2's "The capital of Nigeria is Abuja." is right, but not in the requested one word. Whether that counts depends on your product. So I report both numbers.

**Checkers lie, too.** My first loose checker gave SmolLM2 a point for "Which is larger, 9.11 or 9.9?", because "9.9" appeared in its answer. Reading the full answer: it calls 9.11 greater, and never answers. You met this in Module 3.5: whatever a checker accepts counts as success. Read a sample of the answers that your checker accepts.

**Is 5 against 1 a real difference?** Only the questions on which the models disagree tell you which is better. Here that is one for SmolLM2 and five for Qwen. If the two were equally good, a split this uneven would still happen about once in five times by chance (p = 0.22). A bootstrap over the questions gives an interval from 0.0 to 0.8 for the difference. With 10 questions you cannot tell. With 200 and the same rates, the difference would be beyond doubt. E04 makes you calculate both.

**A fair comparison:**

- The same questions, the same order, the same settings for both. Settings written down, defaults overridden.
- Greedy for checkable answers, or several seeds per question if you sample.
- Checks written before you look at the answers, and a sample of accepted answers read by a person.
- Enough questions, and the uncertainty reported with the result.
- Speed and memory next to quality. Here the smaller model is almost three times faster.

## Technical example

Three settings on one prompt, with the same seed for each.

```python
# Needs the internet: downloads SmolLM2-135M (about 270 MB) the first time.
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

repo, revision = "HuggingFaceTB/SmolLM2-135M", "93efa2f097d58c2a74874c7e644dbc9b0cee75a2"
tok = AutoTokenizer.from_pretrained(repo, revision=revision)
model = AutoModelForCausalLM.from_pretrained(repo, revision=revision).eval()
ids = tok("Here is a short story about a girl who sold oranges in the market:", return_tensors="pt")

settings = {"greedy": dict(do_sample=False, temperature=None, top_p=None, top_k=None),
            "temperature 0.7": dict(do_sample=True, temperature=0.7, top_p=1.0, top_k=0),
            "temperature 1.5": dict(do_sample=True, temperature=1.5, top_p=1.0, top_k=0)}
for name, kw in settings.items():
    torch.manual_seed(0)                                  # the same seed for every setting
    out = model.generate(**ids, max_new_tokens=25, pad_token_id=tok.eos_token_id, **kw)
    print(f"{name}: {tok.decode(out[0, ids.input_ids.shape[1]:]).strip()!r}")
```

It prints:

```text
greedy: '“I was a little girl, and I was very poor. I had no money, and I had no friends'
temperature 0.7: 'Once upon a time, there was a girl named Charlotte. She lived in a village where all the villagers were farmers'
temperature 1.5: 'Ostyatipelete EGeo ’Ask OliveeriPrefixiform palliative drug proud fin knots, Odd flight length % Stop stunning'
```

The temperature 0.7 run and a top-p 0.9 run with the same seed (not shown) both started with "Once upon a time, there was a girl named Charlotte". The same seed draws the same random numbers, so similar settings often share their first tokens. Use several seeds before you conclude that two settings differ.

## Real-life scenario

A team must choose between two open models for a farm advice chat in Pidgin. They write 12 questions, run both, and pick the one with 9 right over the one with 7. In use, the chosen model is worse. What if they had counted the disagreements? They differed on 4 questions, 3 to 1: nothing that luck could not produce. They write 150 questions from real farmer messages, check them before running, and fix all settings. Now the difference is clear, and it goes the other way.

## Common mistakes

- Trusting a model's default generation settings.
- Comparing with sampling and one seed.
- Writing the checks after reading the answers.
- Reporting accuracy on a handful of questions without its uncertainty.
- Forgetting speed and memory in the comparison.

## Check yourself

1. How can `model.generate(input)` give different answers each time without any settings?
2. Why do only the questions on which the models disagree matter for the sign test?
3. What if your checker accepts any answer that contains the right number? Give an example from this lesson.
4. Two models reach 62% and 66% on 50 questions. What do you need to know before choosing?

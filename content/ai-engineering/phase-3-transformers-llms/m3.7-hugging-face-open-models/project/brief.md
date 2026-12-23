# Project: Two Open Models, Ten Questions, One Honest Answer

## The real problem

A small team wants to run an open model on its own server instead of paying for an API. Two candidates are on the table. Someone tried both in a chat window, liked one better, and wants to decide on that. You will make the decision reproducible: the same questions, the same settings, written checks, the cost of each model, and an honest statement of what 10 questions can and cannot show.

Choose any two open-weight **instruction-tuned** models that run on your computer, for example SmolLM2-135M-Instruct and Qwen2.5-0.5B-Instruct. Larger models are fine if your computer allows them. Use a notebook or a script, whichever you prefer.

## What you build

### Part A: read before you download

For each model, from its model card and `config.json`, without loading the weights:

- licence, base model, training data named on the card, and the limitations the card states;
- the exact revision (commit hash) you will use;
- the number of parameters calculated from the config (your E03), compared with the number that the loaded model reports;
- the size of the weights in bf16 and the cache per token.

### Part B: ten questions with written checks

Write 10 questions **before** running any model, each with a check that a program can apply. Include at least:

- two that test format (one word, JSON, yes or no);
- two with a number as the answer;
- one in a language other than English that you can judge yourself;
- one that small models often get wrong, such as comparing 9.11 and 9.9.

Each check gives two scores: **strict** (right and in the requested format) and **loose** (the right answer anywhere in the reply). Write the checks so that a reply that mentions a number without choosing it does not pass.

### Part C: run both models fairly

- Load each model at its pinned revision, with its own tokenizer and its chat template.
- Print `generation_config` for each model, and say what it would change.
- Generate greedily, with all settings written out (`do_sample=False`, `max_new_tokens`, `repetition_penalty=1.0`), and the attention mask.
- Save every reply with its question, model, revision and settings to a file.
- Measure tokens per second for each model on your computer, and say which computer that is.

### Part D: is the difference real?

- Both scores for both models.
- The paired counts, the exact sign test, and a paired bootstrap interval for the difference (your E04).
- One sentence: does this show which model is better? Then: about how many questions would you need?

### Part E: the recommendation

A one-page summary: which model you would take for a named product, and why. Quality, speed, memory, licence and tokens for your users' language all count. Name the two most important limits of your comparison.

### Tests

At least six meaningful tests: your checks on hand-written correct and wrong replies (the 9.11 trap included), the parameter count against the real model, and the statistics on known numbers.

## Out of scope

Fine-tuning, quantization and serving engines. Those come later.

## Hints

- My own run of the two example models, for comparison: SmolLM2-135M-Instruct was right and in format on 1 of 10, right anywhere on 3, at 21.5 tokens per second. Qwen2.5-0.5B-Instruct got 5 and 5, at 7.9 tokens per second, on two CPU cores in float32. Your numbers will differ with your questions and computer.
- With Qwen's default repetition penalty of 1.1, my strict score for Qwen fell from 5 to 4. Settings matter.
- Read every reply that your loose check accepts. My first loose check gave a point for a reply that only mentioned the right number.
- A 135M model loads in a few seconds on a laptop. Start there, and add the larger model when your code works.

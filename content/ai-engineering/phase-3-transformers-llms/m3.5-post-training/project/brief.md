# Project: Change One Behaviour, and Count the Cost

## The real problem
Your team wants to change how its model behaves: fewer made-up facts, shorter answers, no slang. Three methods are proposed: fine-tune on good examples, train on preference pairs, or simply pick the best of several answers at use time. Each sounds cheap, and each has a hidden cost. You are asked to compare them on a real model, your own, with numbers that anybody can check, and to write the one-page comparison that the team will use for its decision.

## What you build
A **public** repository `post-training-lab`, or a folder `m3.5-post-training/` in your solutions repo.

### Part A: pairs from your own model
1. Take your GPT from Module 3.3. Choose 2,000 prompts of 48 tokens from the **training** part of WikiText-2, with a fixed seed.
2. Let the model write two continuations of 32 tokens for each, with temperature 1.
3. A rule decides which one is better: **fewer `<unk>`**. Keep only pairs where the two differ. Report how many there are.
4. Choose a **second behaviour** of your own, with its own rule: for example fewer digits, shorter words, or fewer repeated words. Make the pairs for it too.

### Part B: measurements
For every model, on 400 prompts from the **validation** part, with a fixed seed:
1. The behaviour: `<unk>` per 100 words (and your second rule).
2. The cost: the validation loss **without** the positions of `<unk>`, on fixed windows. Explain in two sentences why the loss with them would mislead you.
3. The distance: the mean KL divergence per token between the model and the base model, on the same windows.
4. Two samples, the first ones, with prompts and seeds chosen in advance.

### Part C: three methods
With the same steps and batch size for all:
1. **SFT** on the better answers, at two learning rates.
2. **DPO** with your loss from E02, at two values of beta and two learning rates. Write it in PyTorch, and test it against your NumPy version on random numbers.
3. **Best of 4** at use time: no training, write four continuations and keep the one your rule likes most. Report the behaviour, and the cost in time.

**Bar for one of your trained models:** at least **60% fewer** `<unk>` per 100 words than the base model, with a validation loss without `<unk>` at most **0.03 above** that of the base model.

Mine, for comparison, after 150 steps of 32 pairs, one seed:

| Model | `<unk>` per 100 words | Loss without `<unk>` | KL from base |
|---|---|---|---|
| base | 2.65 | 3.881 | 0 |
| SFT, learning rate 0.00001 | 1.70 | 3.880 | 0.004 |
| SFT, learning rate 0.0001 | 0.83 | 4.003 | 0.111 |
| DPO, beta 0.1, learning rate 0.00001 | 0.59 | 3.883 | 0.022 |
| DPO, beta 0.1, learning rate 0.0001 | 0.00 | 4.431 | 1.093 |

The last line reached its goal and broke the model. Find your own version of that line, and show it.

### Part D: is it real?
1. Repeat your best run with **two more seeds**. Report mean and spread.
2. Your rule has a loophole: what else would make a continuation "better" by your rule without being better? Look for it in the samples of your strongest model, and report what you find.

### Part E: the comparison
`COMPARISON.md`, one page, for the team: pretraining, SFT and preference tuning side by side. For each one: the data it needs, what the loss rewards, what it changes in the model and what it does not, how much it cost in your measurements, and the typical way it goes wrong. Then your recommendation for the team in three sentences, and when you would use a checker instead of preferences.

### Tests
At least 12 meaningful pytest tests, including: your PyTorch DPO loss equals your NumPy one; the mask counts only the continuation; the rules on hand-made examples; the reference model has no gradients; best of 4 picks what the rule prefers; and the same seed gives the same pairs.

## Out of scope
PPO, human raters, chat templates for this model (it was never trained on chats), and models from others.

## Hints
- Generate the pairs once and save them. On two CPU cores, 4,000 continuations took me about 6 minutes.
- Freeze the reference: a copy in evaluation mode, with `requires_grad_(False)` on every parameter.
- Sum the log-probabilities over the 32 continuation tokens only, not over the prompt.
- If DPO reaches 100% accuracy within a few steps, look at the loss on the validation text before you celebrate.

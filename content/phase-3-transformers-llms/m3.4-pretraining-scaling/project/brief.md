# Project: A Training Plan for a Billion Parameters

## The real problem
A university in Nigeria wants to train its own language model of about a billion parameters, for English, Pidgin, Hausa, Igbo and Yoruba. The board will decide in one meeting whether to pay for it. Before that, they want a plan from you: how many tokens, how much compute, how many GPU-hours, what it costs, where the data comes from, and how sure you are. Your plan must rest on your own measurements, not on a blog post.

## What you build
A **public** repository `training-plan-1b`, or a folder `m3.4-training-plan/` in your solutions repo.

### Part A: your own scaling study
With your GPT from Module 3.3, on WikiText-2:
1. **Size.** At least five sizes, from about 150,000 to 2.5 million parameters, all with the same tokens. Mine used 1,228,800 tokens per run, 600 steps of 16 windows, and took between 33 seconds and 2.5 minutes each on two CPU cores.
2. **Data.** One size, at least four amounts of tokens, each with its own learning rate schedule.
3. Save every run in `runs.jsonl`: size, tokens, FLOPs, time, validation loss.

Compare with my values if you used similar settings. The validation losses of my five sizes were 5.242, 4.820, 4.592, 4.519 and 4.426. For the model with 725,664 parameters, they were 5.532, 5.065, 4.592 and 4.202, with 0.3, 0.6, 1.2 and 2.5 million tokens.

### Part B: the curves
1. Fit `E + A · N^(-alpha)` to the sizes and `E + B · D^(-beta)` to the amounts of data, with your code from E02.
2. For both, fit without the largest run and predict it. Report the error.
3. Charts with logarithmic axes: the runs, the curve, and the held-back point.
4. Answer in three sentences: at your scale, what was the bottleneck, size or data? How do you know?

### Part C: the plan
`PLAN.md`, at most three pages, for the board:
1. **The model.** `d`, layers, heads, vocabulary and context, with the number of parameters calculated by your E01 and checked by building the model in PyTorch (on the `meta` device it needs no memory).
2. **Tokens.** By the rule of 20 per parameter, by the replicated Chinchilla constants, and a third choice of your own for a model that will be used a lot. Pick one, and explain why.
3. **Data.** Where do the tokens come from for each language? Find real, public data sets with their size and licence, and say how many tokens of each one you would use. If a language does not have enough, say so, and say what you do about it.
4. **Compute.** FLOPs (including attention for your context), GPU-hours for **two** GPU types with the dense bf16 values from their data sheets, and three utilizations: 25%, 40% and 55%.
5. **Money.** Prices from two real cloud providers, with the date on which you looked. A table: GPU type, utilization, hours, cost. Add 30% for failed runs, tests and evaluation, and say why.
6. **Memory and machines.** How many GPUs are needed for training, and how many to use the model. Show your calculation.
7. **Risks.** Three things that could make the plan fail, and what you would check first.
8. **Your confidence.** Which numbers are measured, which are taken from papers or data sheets, and which are guesses? Mark each one.

### Part D: the data pipeline in small
`clean.py`: your filters from E03 on at least 2,000 real documents in two or more of the five languages. Report how many are removed by each filter. Look at 20 removed documents of each language: did a filter remove good text by mistake? Then improve it.

### Part E: one MoE question
The board asks: "Would an MoE with 8 experts be better?" Calculate total and active parameters, memory for training and use, and FLOPs per token for a version with the same active size as your plan. Answer in one paragraph, with the numbers.

### Tests
At least 12 meaningful pytest tests, including: your parameter formula against a model built in PyTorch, the FLOPs and GPU-hours on a case that can be checked by hand, the fit recovering an invented law, and your filters on hand-made examples in at least two languages.

## Out of scope
Training the large model, more than one GPU, and fine-tuning (Module 3.5).

## Hints
- A curve is honest only if it predicts a run it has not seen.
- The H100 data sheet gives bf16 values *with sparsity* and a footnote. Read the footnotes.
- Three utilizations are not a lack of decision. They show the board what depends on the quality of the training code.
- If the numbers of your plan surprise you, check the units first: billions or millions, bytes or bits, seconds or hours.

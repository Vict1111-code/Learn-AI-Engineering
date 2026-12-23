# Project: Your Own GPT

## The real problem
Your company thinks about training a small language model on its own documents. Before anybody pays for a GPU, the management wants to see one complete run from raw text to written text: made by you, understood in every line, measured against a simple solution, and with an honest list of what the result cannot do. This is the first model in the course that is yours from the first byte to the last word. You will keep using it in Modules 3.4 to 3.6.

## What you build
A **public** repository `gpt-from-scratch`, or a folder `m3.3-gpt/` in your solutions repo.

### Part A: from text to tokens
1. Download `data.py` below: three parts of WikiText-2, about 13 MB.
2. Train **your** tokenizer from Module 3.1 on the training part only, with 4,096 tokens. Save the three parts as arrays of token numbers.
3. Check: decoding the numbers gives back the text exactly.

### Part B: the model
`model.py`: your GPT from E01 with **your** block from Module 3.2. Tied weights, starting values as in lesson 1, and rotary positions. No finished attention or transformer layers, but `F.scaled_dot_product_attention` is allowed for speed.

### Part C: check before you fly
`checks.py` runs in under three minutes and prints one line for each check with its result:
1. no output changes when a later token changes
2. the first loss is within 0.1 of `log(4096)`
3. one batch is learned by heart, with a loss below 0.05
4. the invented language of E04 is learned to within 4% of its floor, with *your* model
5. stopping after 20 steps and continuing for 20 gives the same weights as 40 steps in one go

### Part D: the baseline
A counting model: how often does each token follow the last one, two and three? Mix long and short groups, so that a group that was never seen does not cost you everything. Report bits per character on the test part. Mine reached **1.60** with two tokens back.

### Part E: the run
1. Compare at least three learning rates, a factor of 10 apart, with 300 steps each.
2. Then the long run, with logs, a measurement on fixed validation windows every 250 steps, and checkpoints.
3. **Bar:** at most **1.52 bits per character** on the complete test part, with windows of 128 tokens side by side, and clearly better than your counting model.

| My run | |
|---|---|
| Model | `d` = 192, 6 heads, 4 blocks, context 128, 2,557,632 parameters |
| Training | 2,000 steps, 32 windows each, AdamW (0.9, 0.95), learning rate 0.002 with 100 steps of warm-up, weight decay 0.1, clipping at 1 |
| Time | about 19 minutes on 2 CPU cores |
| Test | loss 3.51 per token, 1.45 bits per character |

Touch the test part **once**, at the end. All decisions are made with the validation part.

### Part F: two questions of your own
Change two things, each in its own run, with your prediction written down *before* it. For example: no weight tying, half the context, a vocabulary of 1,024 instead of 4,096, more blocks with a smaller `d`, dropout. With another vocabulary you must compare in bits per character. Do not draw conclusions from 300 steps about 2,000.

### Part G: let it write
`sample.py --prompt "..." --n 200 --temperature 0.8 --seed 0`. In `samples.md`: five prompts and three temperatures, chosen and committed *before* the first output, with the first output of each. Then the test for copying: the longest piece of each output that appears word for word in the training part.

### Part H: the model card
`MODEL_CARD.md`, one page: what it is, data and licence, how it was trained, results next to the baseline, what it can do, what it cannot do, and for what nobody should use it. Write it for the management.

### Tests
At least 15 meaningful pytest tests, including all of your exercises that apply here, the counting model (its probabilities add up to 1), continuing from a checkpoint, and the test for copying on a small example.

## Out of scope
More than one GPU, pretrained weights, chat, and a KV cache (Module 3.6).

## Hints
- No GPU? The run above was made without one. If your computer is slower, use fewer windows per step and more steps.
- Encode each different chunk only once and remember the result. Otherwise the tokenizer needs longer than the training.
- A loss far below 3 on the validation part is a bug, not a success. Look at `y` and at the mask.
- After about 750 steps, my model only just reached the counting model. Do not give up too early.
- Do not start two runs at the same time on one computer. I did, and each was more than four times slower.

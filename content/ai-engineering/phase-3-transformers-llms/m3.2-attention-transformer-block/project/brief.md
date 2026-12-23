# Project: The Annotated Transformer Block

## The real problem
Your team wants to use and change open models, but nobody can read their code with confidence. When something breaks, everybody guesses. You are asked for a small, complete and *explained* transformer block. New colleagues shall read it in one hour, see the shape at every step, and find in your measurements what each part is good for. In Module 3.3 you will build your GPT from exactly this code, so build it well.

## What you build
A **public** repository `annotated-transformer-block`, or a folder `m3.2-transformer-block/` in your solutions repo.

### Part A: the block
1. `block.py`: RMSNorm, rotary positions, causal multi-head attention, a feed-forward part with a gate, and the block with normalization before each part. Written by you, from the exercises. No finished attention or transformer layer from a library.
2. Every line that changes a shape has a comment with the new shape. Choose sizes that are all different, such as `b = 2`, `t = 7`, `d = 48`, 6 heads.
3. **Proof 1:** with the same weights and without positions, your attention gives the same output as `nn.MultiheadAttention`, with and without a mask, up to 1e-5.
4. **Proof 2:** your rotary attention gives the same output as `scaled_dot_product_attention` with queries and keys that you have turned yourself.
5. **Proof 3:** changing token `i` never changes an output before `i`. Test it for every `i`.
6. **Proof 4:** the number of parameters by your formula is the number that PyTorch counts.

### Part B: the picture
`EXPLAINED.md`, at most three pages: a drawing of the block with the shape at **every** arrow (by hand and photographed is fine), and for each part three sentences: what goes in, what it does, and what would go wrong without it. A person who has finished Phase 2 must understand it. Let one person read it, and write down the first question they asked.

### Part C: a machine that copies
Download `task.py` below. It makes a random sequence of symbols followed by the same sequence. The model has to predict the second half.
1. Train a small model: embedding, two of your blocks (`d = 64`, 4 heads), a last norm, an output layer. Draw the length of each batch between 5 and 20. My model needed about 200 steps with AdamW, learning rate 0.003, and 64 sequences per batch. It took less than 15 seconds on a CPU.
2. **Bar:** at least 98% correct with length 20, for three seeds.
3. Do the same with **one** block. Explain the result in at most five sentences.
4. Show the attention weights of both layers as pictures, for one sequence. Which heads look at the token directly before? Which ones look at the token *after* the last appearance of the same symbol? Measure it as a number too, averaged over 500 sequences.

### Part D: take it apart
Remove or change one part at a time, with at least three seeds each: residual, positions, normalization, feed-forward, the division by the root of `d`, one head instead of four, learned instead of rotary positions. One table with the accuracy at length 20, and at length 40, which the model has never seen.

My values at length 20, to compare: complete 100%, without residual 6 to 10%, without positions 49 to 51%. Most of the others stay at 100%.

Then the most important part: choose **one** part that seemed useless, and invent an experiment in which it matters. Another task, more layers, a larger `d`, or other starting values are all allowed. Write down what you expect *before* you run it. If you were wrong, report that. It earns full points.

### Part E: what does it cost?
Measure the time of one block for 128, 256, 512, 1,024 and 2,048 tokens. Draw it. From where does attention cost more than feed-forward on your computer? What does this mean for long texts?

### Tests
At least 12 meaningful pytest tests, including the four proofs, the length of vectors after turning, a block that adds nothing if its last matrices are 0, and an error for sizes that do not fit.

## Out of scope
Real text (that is Module 3.3), the cache for fast writing (Module 3.6), and dropout.

## Hints
- If it does not learn, first try to learn a single batch by heart, as in Module 2.6.
- Look at the size of your starting values. With embeddings that start at a spread of 0.3, I needed 150 to 200 steps. With 0.01 it took about 550, and one of three seeds did not reach the bar in 600 steps.
- 100% with **one** block means that the future leaks, or that all your sequences have the same length. Then the model simply looks back by a fixed number of steps.
- Set the seed for the model *and* for the data.

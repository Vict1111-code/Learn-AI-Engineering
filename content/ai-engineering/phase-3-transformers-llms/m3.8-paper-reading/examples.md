# Example report: one summary, done well and done badly

The seven summaries of your project follow one form. Here is a summary of a paper that is **not** in the seven, so you can see the form without a model answer to copy: speculative decoding, which you met in Module 3.6. It has about 290 words and passes `check_notes.py`.

## Example 1. A good summary

> ### Fast Inference from Transformers via Speculative Decoding
> 
> https://arxiv.org/abs/2211.17192 (Leviathan, Kalman and Matias, version 2, 2023)
> 
> #### Problem
> 
> A large language model writes one token per run, and each run must wait for the one before. For large models, these runs are limited by memory traffic, not by arithmetic, so the hardware sits partly idle. Earlier ways to speed up generation changed the model or its training, and changed its outputs.
> 
> #### Idea
> 
> Let a small model guess the next few tokens, then check all the guesses with one run of the large model, and keep the ones the large model would also have produced. A clever acceptance rule makes the result exactly the distribution of the large model, also when sampling. When a guess is rejected, the rule samples a corrected token, so every run of the large model gives at least one token.
> 
> #### Evidence
> 
> On English to German translation with T5-XXL (11 billion parameters), using T5-small (77 million) to guess 7 tokens, generation was 3.4 times faster with greedy decoding and 2.6 times faster with sampling, against the standard T5X implementation. The outputs are identical by construction, and the paper proves it. A larger guesser was accepted more often (82% against 75%) but gave less speed (1.7 times), because its own guesses cost time.
> 
> #### Limitation
> 
> All speed measurements use one request at a time on a single TPU. A server that already batches many users has less idle hardware, so the gain may be much smaller there. The method also costs extra computation for rejected guesses, and was measured only on T5 models.
> 
> #### What I would test
> 
> The speed-up on my own GPT from Module 3.6 with batch sizes 1, 8 and 32.

**Why it works.**

| Section | What it does right |
|---|---|
| Problem | names what failed before and why the hardware is idle |
| Idea | one plain sentence first, then the key detail |
| Evidence | baseline, model sizes, numbers and what they measure |
| Limitation | points at what the experiments did not cover, with a reason |

## Example 2. The same paper, done badly

> **Speculative decoding**
>
> **Problem:** LLMs are slow.
>
> **Idea:** The authors introduce speculative decoding, an algorithm to sample from autoregressive models faster without any changes to the outputs.
>
> **Evidence:** It is 2X-3X faster.
>
> **Limitation:** Needs two models.

**What is wrong.**

| Section | Problem |
|---|---|
| Problem | no reason why they are slow, nothing on earlier attempts |
| Idea | copied almost word for word from the abstract, and it does not say how |
| Evidence | faster than what, on which model, with which settings? |
| Limitation | true but shallow; misses the batch size of 1, the most important limit |

**Scenario.** *A teammate reads only Example 2 and switches it on in production with 32 users per batch.* The speed-up may be much smaller than promised. Example 1 would have warned them.

## Example 3. Checking a number while you read

The abstract promises 2 to 3 times faster. Table 2 shows where that range comes from:

```python
draft = {"T5-small": (0.75, 3.4), "T5-base": (0.80, 2.8), "T5-large": (0.82, 1.7)}
for name, (accepted, speedup) in draft.items():
    print(f"{name:9} accepts {accepted:.0%} of guesses, {speedup}x faster")
```

It prints:

```text
T5-small  accepts 75% of guesses, 3.4x faster
T5-base   accepts 80% of guesses, 2.8x faster
T5-large  accepts 82% of guesses, 1.7x faster
```

**Scenario.** *Someone proposes the largest guesser "because it is most accurate".* The table says the opposite: the best guesser is not the most accurate one, but the one that is cheap enough.

## Example 4. Limitation or complaint?

| Written | Verdict |
|---|---|
| "It needs a lot of compute." | complaint: true of most papers, says nothing specific |
| "Only measured with one request at a time." | limitation: names what is missing |
| "I do not like reinforcement learning." | opinion, not a limitation |
| "Win rates were judged by GPT-4, checked against a small human study." | limitation with the paper's own answer to it |

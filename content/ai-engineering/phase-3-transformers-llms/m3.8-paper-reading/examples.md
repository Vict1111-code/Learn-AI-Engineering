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

## Example 5. How wide is a benchmark score?

An invented model answers 500 questions. Its score, a bootstrap interval as in E04, and two rivals from the same table.

```python
import numpy as np

rng = np.random.default_rng(0)
truth = rng.random(500) < 0.70              # invented: which of 500 questions a model gets right
score = truth.mean()
boot = truth[rng.integers(0, 500, size=(2000, 500))].mean(axis=1)
low, high = np.quantile(boot, [0.025, 0.975])
print(f"score {score:.1%}, 95% interval {low:.1%} to {high:.1%}")

for name, other in [("rival A", 0.689), ("rival B", 0.601)]:
    se = np.sqrt(score * (1 - score) / 500 + other * (1 - other) / 500)
    verdict = "a tie" if abs(score - other) <= 1.96 * se else "a real gap"
    print(f"{name} at {other:.1%}: difference {score - other:+.1%}, noise ±{1.96 * se:.1%}, {verdict}")
```

It prints:

```text
score 66.2%, 95% interval 62.2% to 70.2%
rival A at 68.9%: difference -2.7%, noise ±5.8%, a tie
rival B at 60.1%: difference +6.1%, noise ±6.0%, a real gap
```

On 500 questions, a score is only known to about ±4 points, and a difference between two models to about ±6. Rival A is "better" by 2.7 points, which is well inside the noise. Rival B is worse by 6.1 points, just outside it.

**Scenario.** A paper puts rival A in bold as the new best. *What if* you wrote "A beats the model by 2.7 points" in your summary? You would be repeating noise. Write "A and the model are tied on this benchmark of 500 questions", and give the interval.

## Example 6. From FLOPs to GPU-days

GPT-3's paper gives its training compute. What does that mean in chips and weeks? The peaks are from the chips' data sheets, and the utilisation is a guess that you vary.

```python
flops = 3.14e23                  # GPT-3's training compute, from its paper
for chip, peak in [("V100, fp16 tensor cores", 125e12), ("A100, bf16", 312e12)]:
    for mfu in (0.3, 0.5):
        gpu_days = flops / (peak * mfu) / 86400
        print(f"{chip:24} at {mfu:.0%} of peak: {gpu_days:9,.0f} GPU-days, "
              f"{gpu_days / 1024:4.0f} days on 1,024 GPUs")
```

It prints:

```text
V100, fp16 tensor cores  at 30% of peak:    96,914 GPU-days,   95 days on 1,024 GPUs
V100, fp16 tensor cores  at 50% of peak:    58,148 GPU-days,   57 days on 1,024 GPUs
A100, bf16               at 30% of peak:    38,828 GPU-days,   38 days on 1,024 GPUs
A100, bf16               at 50% of peak:    23,297 GPU-days,   23 days on 1,024 GPUs
```

The same number of FLOPs is three months or three weeks, depending on the chip and how well the code uses it. A paper that gives only one of these numbers leaves you to guess the others; E07 turns this into a check of claims like "trained in 21 days on 512 GPUs".

**Scenario.** *A funder asks whether a lab could have trained a GPT-3-sized model in one week on 1,024 A100s.* At 50 % utilisation it takes 23 days. One week would need far more than the peak, so something in the claim is different from what it seems.

## Example 7. Which F1 is in the table?

Invented appendix counts for a classifier with a large class and two small ones, as in E05.

```python
# Invented appendix counts of a three-class classifier: (tp, fp, fn) per class.
classes = {"true news": (850, 60, 40), "fake news": (40, 25, 35), "satire": (5, 10, 20)}


def f1(tp, fp, fn):
    p, r = tp / (tp + fp), tp / (tp + fn)
    return 2 * p * r / (p + r)


for name, c in classes.items():
    print(f"{name:10} F1 {f1(*c):.1%}")
total = [sum(c[i] for c in classes.values()) for i in range(3)]
print(f"micro F1 {f1(*total):.1%}, macro F1 {sum(f1(*c) for c in classes.values()) / 3:.1%}")
```

It prints:

```text
true news  F1 94.4%
fake news  F1 57.1%
satire     F1 25.0%
micro F1 90.4%, macro F1 58.9%
```

The same counts give an F1 of 90.4 % or 58.9 %. Micro F1 is dominated by the large class, which is easy. Macro F1 lets the small, hard classes count as much, and satire at 25 % pulls it down.

**Scenario.** A paper reports "F1 90.4" and calls the model good at spotting satire. *What if* you recompute the F1 per class from its appendix? Satire is found a quarter of the time. Your summary says which average the paper used, and what it hides.

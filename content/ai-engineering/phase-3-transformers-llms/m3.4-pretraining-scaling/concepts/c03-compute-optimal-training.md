---
id: c03
title: "Compute-optimal training: how to spend a budget"
minutes: 70
---

## In plain words

You have a fixed amount of money for a school. You can hire a very clever teacher who only has time for two lessons, or an ordinary one who teaches all year. Neither extreme is best: the best school balances teacher and teaching time. A training budget is split the same way, between the size of the model and the amount of text it reads. A rule of thumb says about 20 tokens of text for every parameter. Remember this: for a fixed budget, a smaller model that reads more often beats a huge one that reads little.

## Concept

You have a fixed budget, in GPU-hours or in money. You can spend it on a large model that reads little, or a small model that reads a lot. One of them is the best choice, and for years most teams chose wrongly: their models were too large for their data. The answer has a simple rule of thumb, and a large but.

## Deep dive

**Count the work.** Training costs about `6 · N · D` FLOPs: `N` parameters, `D` tokens. Two for each parameter and token in the forward pass, four in the backward pass. Your model from Module 3.3 needed about 1.3 · 10¹⁴, a few minutes of a modern GPU. A model with a billion parameters and 20 billion tokens needs 1.2 · 10²⁰.

**From FLOPs to hours.** Divide by the speed of the GPU and by your real utilization. NVIDIA's data sheet for the H100 gives 1,979 teraFLOPS for bf16, but with a footnote: this is *with sparsity*, a special case. Without it, the value is half, about 989. And nobody reaches the full value: a share of 30 to 50% is common for good training code. Here I assume 40%. Measure your own.

**The rule of thumb.** The Chinchilla paper concluded that size and data should grow together: double the compute, and both get about 1.4 times larger. The model Chinchilla itself had 70 billion parameters and read 1.4 trillion tokens, about **20 tokens per parameter**. Its smaller size beat a model four times as large that had read less.

**The but, part 1: the constants are uncertain.** The paper estimated the curve in three different ways. A later replication found that the published constants of one of them do not fit the data well. With those constants, the best choice for Chinchilla's own budget is about 59 tokens per parameter. With the replicated constants it is about 18, close to what Chinchilla really did. A small change in a fitted exponent moves the answer a lot. Use the rule, but do not treat 20 as a law of nature.

**The but, part 2: the use costs money too.** "Compute-optimal" means: the lowest loss for the training budget. But a model is trained once and used millions of times, and each use costs about `2 · N` per token. A smaller model trained on far more tokens is a little worse per FLOP of training, and much cheaper to use. Many open models are trained on many times more than 20 tokens per parameter for exactly this reason.

**The but, part 3: the data must exist.** 20 tokens per parameter for 70 billion parameters is 1.4 trillion *good* tokens. In many languages, they do not exist. Repeating data helps for a few rounds, and then less and less.

**Memory.** Training with AdamW in mixed precision needs about 16 bytes per parameter, plus the activations: 16 GB for a billion parameters. To use the model in bf16, 2 bytes per parameter are enough. So a model that one GPU can *use* may need several to *train*.

## Technical example

Two plans for a billion parameters, and the best size for Chinchilla's budget with two sets of constants.

```python
import numpy as np

def plan(n, tokens, peak=989e12, utilization=0.4, dollars_per_hour=None):
    flops = 6 * n * tokens
    hours = flops / (peak * utilization) / 3600
    line = f"{n / 1e9:>4.1f} billion parameters, {tokens / 1e9:>5.0f} billion tokens: {flops:.1e} FLOPs, {hours:>8,.0f} GPU-hours"
    return line + (f", about ${hours * dollars_per_hour:,.0f}" if dollars_per_hour else "")

print(plan(1e9, 20e9))                       # about 20 tokens per parameter
print(plan(1e9, 200e9))                      # ten times longer: a smaller model that is cheap to use
print(f"the model of Module 3.3: {6 * 2.56e6 * 8.2e6:.1e} FLOPs")
print(f"memory to train 1 billion with AdamW: {16 * 1e9 / 1e9:.0f} GB plus activations; to use it in bf16: {2 * 1e9 / 1e9:.0f} GB")

chinchilla = dict(E=1.6934, A=406.4, B=410.7, alpha=0.3392, beta=0.2849)
replication = dict(E=1.8172, A=482.01, B=2085.43, alpha=0.3478, beta=0.3658)
flops = 6 * 70e9 * 1.4e12                    # the compute of the Chinchilla model
size = np.logspace(8, 13, 20001)
for name, c in (("published", chinchilla), ("replication", replication)):
    loss = c["E"] + c["A"] / size ** c["alpha"] + c["B"] / (flops / (6 * size)) ** c["beta"]
    best = size[loss.argmin()]
    print(f"{name:<12} best size {best / 1e9:5.1f} billion, {flops / (6 * best) / best:4.1f} tokens per parameter")
```

Running it prints:

```text
 1.0 billion parameters,    20 billion tokens: 1.2e+20 FLOPs,       84 GPU-hours
 1.0 billion parameters,   200 billion tokens: 1.2e+21 FLOPs,      843 GPU-hours
the model of Module 3.3: 1.3e+14 FLOPs
memory to train 1 billion with AdamW: 16 GB plus activations; to use it in bf16: 2 GB
published    best size  40.7 billion, 59.2 tokens per parameter
replication  best size  73.0 billion, 18.4 tokens per parameter
```

84 GPU-hours, at 40% of 989 teraFLOPS, for the plan by the rule of thumb. Ten times more data costs ten times more, and gives a model that is better and just as cheap to use. The last two lines are the uncertainty in numbers: the same paper, the same data, and a factor of three between the recommendations.

## Real-life scenario

A bank wants a model of its own for customer chats in English and Pidgin, and has a budget of 20,000 GPU-hours. A consultant recommends 7 billion parameters. What if you calculate? At 40% of 989 teraFLOPS, 20,000 hours are about 2.8 · 10²² FLOPs. 7 billion parameters could read about 680 billion tokens, almost 100 per parameter. Sensible, if those tokens exist. In Pidgin they do not, and much of it would be repeated. And the chat must answer in under a second for thousands of customers. The team chooses 1 billion with as much good data as possible, plus fine-tuning on their own chats (Module 3.5). They reach the target with half the budget.

## Common mistakes

- Using the peak FLOPS from the data sheet without reading the footnote.
- Assuming 100% utilization.
- Forgetting the optimizer and the activations in the memory.
- Optimizing only for the training cost when the model will be used for years.
- Treating 20 tokens per parameter as exact.

## Check yourself

1. How many FLOPs does it cost to train 3 billion parameters on 60 billion tokens?
2. Why can a model that fits on one GPU for use need four GPUs for training?
3. What if your utilization is only 15%? What does that do to the plan, and where would you look first?
4. Name two reasons to train a model on many more than 20 tokens per parameter.

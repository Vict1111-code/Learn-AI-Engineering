---
id: c02
title: "Loading a model, and looking inside it"
minutes: 60
---

## In plain words

Loading an open model is like opening the bonnet of a car someone else built. You find the same parts you built yourself in Module 3.3, an engine of layers, attention and feed-forward parts, only bigger and made by others. With two lines of code you can ask it which words it expects next, and how sure it is. Remember: an open model is not magic, it is your own GPT with more layers and better training, and you can look at every number.

## Concept

With `transformers`, two lines load a model and its tokenizer: `AutoTokenizer.from_pretrained` and `AutoModelForCausalLM.from_pretrained`. The model is a PyTorch module like your GPT, only larger and trained. Everything you measured in your own model, you can measure in it: the probabilities of the next token, the probability of a whole answer, and the attention of every head in every layer.

## Deep dive

**What `from_pretrained` does.** It reads `config.json`, builds the architecture (here `LlamaForCausalLM`, close to your block from Module 3.2), downloads the weights once into a cache, and loads them. `dtype` decides the number format: float32 needs 4 bytes per parameter, bfloat16 2. SmolLM2-135M took 2 seconds to load from the cache on my computer.

**The output.** `model(input_ids)` returns `logits` of shape `(batch, tokens, vocabulary)`, as in your GPT. The last position gives the next token. With `output_attentions=True` it also returns the weights of every layer, `(batch, heads, tokens, tokens)`. For that you need `attn_implementation="eager"`, because some faster attention code never builds that table.

**Reading the next token.** For "The capital of Nigeria is", SmolLM2-135M gives " Abu" 17%, " the" 15% and " Lag" 4%. Three lessons in one line:

- The model does not hold a fact like a database. It holds probabilities. The right answer is the most likely next token here, but only just.
- " Abu" is a piece. The model has to continue with "ja" afterwards. The probability of the whole answer is a product over its tokens, which is what you calculate in E01.
- A 4% chance for Lagos means that sampling picks it about once in 25 tries.

**Attention sinks.** Look at where the attention goes. In SmolLM2-135M, for a sentence of 32 tokens, the heads of the first five layers give on average 15% of their attention to the very first token. In the last five layers, 61%. 107 of 270 heads give it more than half. The first token is "The", which hardly matters for the meaning.

The authors of a paper on long texts describe the same pattern in other models. Softmax forces each head to give away a total of 1, also when it finds nothing useful. The first token is visible to every later token, so models learn to use it as a place to put attention that has nowhere to go: an **attention sink**. Their practical finding: if you drop the first tokens from the cache to save memory, the model breaks. Keep them.

**Counting parameters.** `sum(p.numel() for p in model.parameters())` counts a tied table once, which is right. The config tells you the same without downloading anything (E03).

## Technical example

The next token and the attention sink in SmolLM2-135M.

```python
# Needs the internet: downloads SmolLM2-135M (about 270 MB) the first time.
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

repo, revision = "HuggingFaceTB/SmolLM2-135M", "93efa2f097d58c2a74874c7e644dbc9b0cee75a2"
tok = AutoTokenizer.from_pretrained(repo, revision=revision)
model = AutoModelForCausalLM.from_pretrained(repo, revision=revision, attn_implementation="eager").eval()
print(f"{sum(p.numel() for p in model.parameters()):,} parameters, {model.config.num_hidden_layers} layers")

with torch.no_grad():
    ids = tok("The capital of Nigeria is", return_tensors="pt")
    probs = model(**ids).logits[0, -1].softmax(-1)
    top = probs.topk(5)
    print("next token:", [(tok.decode([int(i)]), round(float(p), 3)) for p, i in zip(top.values, top.indices)])

    ids = tok("The farmers of Benue State harvested yams, rice and maize before the rains came, "
              "and they sold most of it at the market in Makurdi.", return_tensors="pt")
    attentions = model(**ids, output_attentions=True).attentions      # one (batch, heads, t, t) per layer
    on_first = [float(a[0, :, 8:, 0].mean()) for a in attentions]      # from token 8 on, averaged over heads
    print(f"attention on the first token: layers 1-5 {sum(on_first[:5]) / 5:.0%}, layers 26-30 {sum(on_first[-5:]) / 5:.0%}")
```

It prints:

```text
134,515,008 parameters, 30 layers
next token: [(' Abu', 0.17), (' the', 0.153), (' named', 0.043), (' located', 0.041), (' Lag', 0.04)]
attention on the first token: layers 1-5 15%, layers 26-30 61%
```

Notice what the code does not need: no training, no gradient, no GPU. Inspecting a model with 135 million parameters takes a few seconds on an ordinary computer.

## Real-life scenario

A team builds a classifier on top of a small open model: "Is this message a complaint, yes or no?" They read the generated answer, and it is right in 80% of cases. What if they compared the probabilities of " yes" and " no" directly, as you do in E01? That gives them a number between 0 and 1 for every message. They can choose the threshold, and see which messages the model finds hard. Their accuracy rises to 87%, and every decision has a confidence that a person can review.

## Common mistakes

- Forgetting `model.eval()` and `torch.no_grad()` when only reading.
- Asking for attention weights with an attention implementation that does not build them.
- Taking the most likely first token for the whole answer.
- Comparing probabilities from two models with different tokenizers token by token.
- Loading in float32 and then wondering about the memory.

## Check yourself

1. What shape do the logits have for a batch of 2 prompts of 7 tokens, with a vocabulary of 49,152?
2. Why can a correct answer start with a token of only 17% probability?
3. What is an attention sink, and why does the first token become one?
4. What if you drop the first four tokens from the KV cache of a long conversation?

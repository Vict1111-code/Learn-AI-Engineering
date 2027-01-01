---
id: c04
title: Quantization
minutes: 45
---

## In plain words

Think of writing prices to the nearest naira instead of to the kobo. The numbers take less space and are quicker to read, and for most purposes nobody notices the difference. For a few customers, the rounding matters, so a careful shop checks those customers before it changes every price tag. The one thing to remember: fewer digits save memory and time, but test the quality on your own cases first.

## Concept

**Quantization** stores weights (and sometimes the KV cache or activations) in fewer bits. Instead of a 16-bit number per weight, you keep an 8-bit or 4-bit integer plus a **scale** shared by a group of weights, and multiply back when you compute. Three things improve at once:

- **Memory**: weights take half (8-bit) or about a quarter (4-bit) of the space, so a model fits on fewer or smaller GPUs and leaves more room for the KV cache.
- **Speed**: decode reads every weight at every step (lesson 3), so fewer bytes means faster steps.
- **Cost**: fewer GPUs, or cheaper ones.

The price is **rounding error**, which can lower quality. How much depends on the model, the method and the number of bits. Typically 8-bit is close to the original, and good 4-bit methods lose a little; below 4 bits losses grow quickly. The only number that counts is your own eval set, measured with the quantised model, including your must-pass cases (Module 5.2).

## Deep dive

**The simplest scheme.** Symmetric quantization with a scale: for a group of weights, `scale = max(|w|) ÷ qmax`, where `qmax` is 127 for 8 bits and 7 for 4 bits; each weight becomes `round(w ÷ scale)`. Exercise 3 implements it. The error is at most half a step (`scale ÷ 2`) per weight.

**Why groups matter.** Weight matrices have outliers: a few values much larger than the rest. One scale per row means the outlier sets the step size, and every small weight is rounded to a few levels, often to zero. A scale per group of 32 to 128 weights confines the damage to the outlier's own group. Practical 4-bit formats all use groups.

**Smarter methods.** Rounding each weight independently is not the best you can do.

- **GPTQ** quantizes weights one column at a time and adjusts the remaining weights to compensate for the error, using a small set of calibration text.
- **AWQ** (activation-aware weight quantization) observes that a small share of weights matter much more, because they multiply large activations, and scales those channels to protect them before quantizing.
- **GGUF** is the file format used by llama.cpp and tools built on it, with a family of quantization types from 2 to 8 bits, popular for running models on laptops and CPUs.
- **FP8** (8-bit floating point) for weights and activations is supported by recent data-centre GPUs and engines, and is often close to lossless.

Serving engines such as vLLM load several of these formats directly. For popular models, quantised versions are usually published on Hugging Face; check who made them and how they were evaluated.

**What to measure.** Quality on your eval set, overall and per route (Module 5.1): quantization errors are not spread evenly, and long, multi-step or non-English inputs often suffer first. Then speed and memory with a load test. A model that is 1 point worse but fits on one GPU instead of two may be the right trade; a model that fails a must-pass case is not.

**Weight-only versus weights and activations.** Most 4-bit methods quantize only the weights and compute in 16-bit; they help decode (memory-bound) the most. Quantizing activations too (as in FP8 or INT8 schemes) also speeds up prefill, which is compute-bound.

## Technical example

Quantize a row of weights that contains one outlier, with one scale and with groups of 8:

```python
def quantize(values, bits):
    qmax = 2 ** (bits - 1) - 1
    scale = max(abs(v) for v in values) / qmax or 1.0
    return [max(-qmax, min(qmax, round(v / scale))) * scale for v in values]

def max_err(a, b):
    return max(abs(x - y) for x, y in zip(a, b))

row = [0.012, -0.034, 0.021, 0.008, -0.017, 0.029, -0.005, 0.014] * 4
row[3] = 1.6                                     # one outlier, in the first group of 8
for bits in (8, 4):
    whole = quantize(row, bits)
    grouped = [x for i in range(0, len(row), 8) for x in quantize(row[i:i + 8], bits)]
    zeros = sum(1 for a, q in zip(row, whole) if q == 0 and a != 0)
    print(f"{bits}-bit, one scale: {zeros:2} of 31 small weights become 0, "
          f"max error outside the first group {max_err(row[8:], whole[8:]):.4f}")
    print(f"{bits}-bit, groups of 8:                     "
          f"max error outside the first group {max_err(row[8:], grouped[8:]):.4f}")
```

It prints:

```text
8-bit, one scale:  4 of 31 small weights become 0, max error outside the first group 0.0050
8-bit, groups of 8:                     max error outside the first group 0.0001
4-bit, one scale: 31 of 31 small weights become 0, max error outside the first group 0.0340
4-bit, groups of 8:                     max error outside the first group 0.0024
```

With 4 bits and one scale for the row, every small weight becomes zero. With groups, the outlier only spoils its own group of 8; everywhere else the error is tiny.

## Real-life scenario

A company quantized its 70B support model to 4 bits to fit it on one GPU instead of two. Overall eval scores fell by less than a point, so they shipped it. A week later, Spanish-speaking customers' complaints doubled. Their eval set was 90% English; the Spanish slice, when they finally measured it, had dropped by six points. They moved Spanish traffic to the 8-bit model on two GPUs, added a properly sized Spanish slice to the eval set, and tried a different 4-bit method that did better on it.

**What if** their eval set had reported scores per language from the start? The six-point drop would have been visible before release, and the decision would have been "4-bit for English, 8-bit for Spanish" on day one.

## Common mistakes

- Trusting someone else's benchmark instead of your own eval set.
- Looking only at the overall score, not at slices and must-pass cases.
- Quantizing without groups, or below 4 bits without measuring.
- Downloading quantized weights from an unknown source.
- Expecting 4-bit weights to speed up long prompts as much as decoding.

## Check yourself

1. Why does quantizing weights speed up decode?
2. What problem do per-group scales solve?
3. In one sentence each, what do GPTQ and AWQ do differently from plain rounding?
4. Your 4-bit model scores 0.8 points lower overall. What else do you check before shipping it?

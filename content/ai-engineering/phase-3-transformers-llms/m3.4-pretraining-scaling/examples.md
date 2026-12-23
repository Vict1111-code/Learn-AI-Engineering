# Worked examples: Pretraining and scaling

## Example 1. A budget in one line

1 billion parameters, 20 billion tokens: `6 × 10⁹ × 2 × 10¹⁰ = 1.2 × 10²⁰` FLOPs. At 989 teraFLOPS and 40% utilization: `1.2 × 10²⁰ / (989 × 10¹² × 0.4) / 3600 ≈ 84` GPU-hours.

**Scenario.** *What if the utilization is 20%?* Twice the hours. In a plan, the utilization is often the most uncertain number.

## Example 2. Read the footnote

| Data sheet says | What it means for training |
|---|---|
| 1,979 teraFLOPS bf16, marked "with sparsity" | about 989 for normal dense training |
| 80 GB memory | about 5 billion parameters with AdamW, before activations |

## Example 3. Which curve?

Four small runs: 5.24, 4.82, 4.59, 4.52. A straight line in log-log predicts 4.25 for the next size. The real value was 4.43.

**Scenario.** *Why was the line wrong?* All runs had the same 1.2 million tokens, so the loss approaches a floor that comes from the data. A line cannot bend.

## Example 4. Size or data?

| Change | Loss before | Loss after |
|---|---|---|
| 3.5 times the parameters, same data | 4.59 | 4.43 |
| twice the data, same model | 4.59 | 4.20 |

**Scenario.** *What do you buy next: a larger model, or more text?* At this scale, more text, clearly. At another scale the answer can be the opposite. Measure it.

## Example 5. Copies

A press release appears on 100 of 1,000 pages. **Scenario.** *Do you remove all copies?* Keep one. The content may be useful, once. A thousand copies teach the model to repeat it word for word.

## Example 6. Total or active?

8 experts with 5.6 billion each, 2 per token, 1.6 billion shared: 46.4 billion total and 12.8 billion active.

**Scenario.** *How much memory to use it in bf16?* For all 46.4 billion: about 93 GB. Not 26.

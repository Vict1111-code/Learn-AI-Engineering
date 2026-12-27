# Worked examples: Cost and latency control

## Example 1. A ledger row

| Field | Example | Why |
|---|---|---|
| `tenant`, `route` | `kora`, `refund` | Who and which feature is spending |
| `model`, `prompt_version` | `large`, `v7` | What changed when costs moved |
| `input_tokens`, `cached_input_tokens`, `output_tokens` | `3410`, `900`, `320` | What you were billed for |
| `latency_ms`, `ttft_ms` | `6240`, `910` | How it felt |
| `success` | `true` | Cost per success, not per request |

**Scenario.** *The bill went up 40% this month.* With this row on every call, the cause is a group-by on tenant, route and prompt version, not a week of guessing.

## Example 2. Where one request's money goes

```python
parts = {"system": 900, "history": 720, "chunks": 1750, "question": 40}
inp, out = 3.00 / 1e6, 15.00 / 1e6
output = 320
total = sum(parts.values()) * inp + output * out
for name, n in parts.items():
    print(f"{name:9} {n * inp / total:5.0%}")
print(f"{'output':9} {output * out / total:5.0%}")
```

It prints:

```text
system      18%
history     14%
chunks      35%
question     1%
output      32%
```

**Scenario.** *Someone proposes shortening the users' questions.* The question is about 1% of the cost; retrieved chunks are over a third. Trim retrieval first.

## Example 3. Which lever for which problem

| Problem | First lever |
|---|---|
| The same long system prompt on every call | Prompt caching, stable content first |
| A few huge, slow replies | An output cap sized from the length distribution |
| Easy questions on an expensive model | A per-route model choice or a cascade |
| Users wait with a blank screen | Streaming and progress messages |
| Nightly jobs at full price | A batch interface |
| One customer's loop drains the budget | Per-tenant budget and rate limit |

**Scenario.** *The team wants to "switch to a cheaper model" to fix both cost and speed.* Check the table first: streaming and caching may solve the complaint without touching quality.

## Example 4. Reading a cascade sweep

| Threshold | Escalated | Quality | Cost (vs large only) |
|---|---|---|---|
| 0.0 | 0% | 60% | 8% |
| 0.6 | 20% | 70% | 28% |
| 0.75 | 40% | 90% | 48% |
| 1.0 | 100% | 90% | 108% |

**Scenario.** *Product asks for "the cheapest setting with large-model quality".* 0.75: same 90% as the large model at less than half the cost. At 1.0 you pay for both models on every request.

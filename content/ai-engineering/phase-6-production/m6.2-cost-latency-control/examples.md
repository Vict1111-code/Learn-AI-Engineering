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

## Example 5. Cheaper per request, dearer per solved question

Lesson 1 says to measure cost per success. Two models answered the same 1,000 refund questions (synthetic); an unsolved question becomes a support ticket that costs $2.50 of a person's time.

```python
# 1,000 refund questions (synthetic), run on both models
models = {
    "small": {"cost": 0.0009, "solved": 610},
    "large": {"cost": 0.0080, "solved": 940},
}
retry_cost = 2.50          # a failed answer becomes a support ticket that a person handles

for name, m in models.items():
    model_bill = 1000 * m["cost"]
    tickets = (1000 - m["solved"]) * retry_cost
    print(f"{name}: ${m['cost']:.4f} a request, ${model_bill / m['solved']:.4f} a solved question, "
          f"${model_bill + tickets:,.2f} with the tickets")
```

It prints:

```text
small: $0.0009 a request, $0.0015 a solved question, $975.90 with the tickets
large: $0.0080 a request, $0.0085 a solved question, $158.00 with the tickets
```

**Scenario.** *Finance proposes the small model for every refund question because it is nine times cheaper per request.* Per solved question it is still cheaper, but the 390 unsolved questions cost six times the large model's whole bill in staff time.

*What if* the small model solved 900 questions? Then the tickets would cost $250 and the total about $251: still dearer than the large model's $158. Put the price of a failure into the comparison, or the cheap option wins on paper only.

## Example 6. Sizing the output cap from real replies

Lesson 2's second lever. Last week's good replies (synthetic) are mostly short; twenty rambled until the old cap of 4,096 tokens.

```python
import random

rng = random.Random(11)
# output lengths of last week's good replies (synthetic): most short, a few long
lengths = [int(rng.lognormvariate(5.0, 0.5)) for _ in range(2000)]
runaway = [4000] * 20                       # replies that rambled until the old cap
week = lengths + runaway
price = 15.00 / 1e6                         # dollars per output token

for cap in (4096, 1000, 600, 400):
    billed = sum(min(n, cap) for n in week)
    cut_good = sum(1 for n in lengths if n > cap)
    print(f"cap {cap:4}: output bill ${billed * price:6.2f}, good replies cut short: {cut_good}")
```

It prints:

```text
cap 4096: output bill $  6.14, good replies cut short: 0
cap 1000: output bill $  5.24, good replies cut short: 0
cap  600: output bill $  5.12, good replies cut short: 4
cap  400: output bill $  5.01, good replies cut short: 45
```

**Scenario.** *The team wants the tightest cap, to save the most.* Going from 4,096 to 1,000 removes the ramblers and cuts no good reply. Going down to 400 saves another 23 cents and cuts 45 good replies short. Stop at the longest good reply, with a little room.

*What if* the ramblers were a bug, the model repeating itself? A cap stops the bill, not the bug: the user still gets 1,000 tokens of repetition. Count replies that hit the cap as an error signal, and look at them.

## Example 7. What streaming changes, and what it does not

Lesson 4: the total time is the same, but the wait before something appears is not. A model that starts after 0.7 s and writes 60 tokens a second:

```python
ttft, speed = 0.7, 60                       # seconds to the first token, tokens per second

for tokens in (80, 300, 900):
    whole = ttft + tokens / speed
    print(f"{tokens:3} tokens: without streaming the user stares at a spinner for {whole:4.1f} s; "
          f"with streaming the first words appear after {ttft} s")
```

It prints:

```text
 80 tokens: without streaming the user stares at a spinner for  2.0 s; with streaming the first words appear after 0.7 s
300 tokens: without streaming the user stares at a spinner for  5.7 s; with streaming the first words appear after 0.7 s
900 tokens: without streaming the user stares at a spinner for 15.7 s; with streaming the first words appear after 0.7 s
```

**Scenario.** *Users say the assistant "hangs" on long answers.* It does not hang; it writes for 15 seconds before showing anything. Streaming makes the first words appear in under a second, without changing the model or the bill.

*What if* the reply must be checked before anyone sees it, for example by a moderation step? Then stream into a buffer, check it sentence by sentence, and release each sentence once it passes. Users still see progress, and nothing unchecked reaches them.

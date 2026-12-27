# Project: Plan Kora's Own Model Server

## The real problem

Kora Assist now handles about 4 requests a second on average and 12 at the busiest hour, and the hosted API bill is close to $14,000 a month. Two customers in regulated industries have also asked whether their conversations can stay on infrastructure Kora controls. The CTO wants a recommendation: **which open-weight model, at which precision, on which GPUs, how many, and what it would cost**, with numbers that show it meets the product's targets. You will not buy anything; you produce the plan and the reasoning, and a checker holds you to the numbers.

## What you get

From the project files:

- `serving_sim.py`: a small model of LLM serving that you can import.
  - `GPUS`: three GPU types with memory, memory bandwidth, compute and an hourly price (illustrative, rounded from public spec sheets and price lists).
  - `MODELS`: three open-weight models shaped like real 3B, 8B and 70B models with grouped-query attention.
  - `BYTES_PER_PARAM`, `QUALITY`: the precisions you may use and each model's score on Kora's support eval set at each precision.
  - `TRAFFIC`, `SLO`, `API_PRICE`: the load, the targets and the hosted API's price.
  - Functions: `weight_bytes`, `kv_bytes_per_token`, `max_batch` (how many sequences fit in memory), `step_seconds` (one decode step), `prefill_seconds`, `evaluate(plan)` and `feasible(plan)` (the targets a plan breaks).
- `serving_check.py`: checks your `plan.json` and compares its cost with the cheapest plan that meets every target.

A plan looks like this:

```json
{"model": "open-8b", "precision": "int8", "gpu": "A100-80", "gpus_per_replica": 1, "max_batch": 128, "replicas": 3}
```

## The targets

| Target | Value |
|---|---|
| Quality on the eval set | at least 82 |
| Time to first token | at most 1.0 s |
| Time per output token | at most 0.04 s (25 tokens a second for each user) |
| p95 end-to-end time | at most 25 s |
| Capacity | the 12 req/s peak plus 30% headroom |
| Cost | within 10% of the cheapest plan that meets all of the above |

## What you build

1. **`planner.py`**: a script that searches the options and writes `plan.json`. Do not just try plans by hand: work out, for each model, precision and GPU, how large a batch the memory allows, how large the time-per-token target allows, and how many replicas the peak needs. Print the best few options and their costs.
2. **`plan.json`**: your plan. `python serving_check.py` must show no problems.
3. **`PLAN.md`** (one to two pages) for the CTO:
   - the recommendation and its monthly cost, next to the API's cost at the same traffic;
   - why this model and precision (quality against the bar) and why this GPU (memory, bandwidth, price), with the numbers;
   - which constraint decides the batch size and which decides the number of replicas;
   - the break-even: below what average traffic would the API be cheaper? What changes if traffic is mostly in office hours?
   - what the simulation leaves out and how you would check it before committing: a load test with a real engine such as vLLM, the quantized model on the full eval set, cold starts, a GPU failing, and who is on call for it.

## Out of scope

Buying or starting any cloud GPUs. The numbers in `serving_sim.py` are a planning model; lesson 5 explains how to confirm them with a real engine before anyone signs a contract.

## Hints

- Rule out what cannot work first: precisions below the quality bar, and models whose weights do not fit.
- Decode is limited by memory bandwidth: a step reads every weight once plus each sequence's KV cache. A bigger batch makes each step slower but produces more tokens per step.
- Prefill (reading the prompt) is limited by compute and is a large share of each request's GPU time here, because prompts are much longer than replies.
- Two GPUs per replica halve neither the price nor the time; check what they buy you.

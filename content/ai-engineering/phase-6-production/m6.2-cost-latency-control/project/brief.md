# Project: Cut the Bill by Two Thirds, Keep the Customers

## The real problem

Kora Assist (the service from Module 6.1) is a success, and its model bill is now the second-largest cost in the company. The finance lead's request is blunt: **bring next month's bill to at most 35% of this month's**, without customers noticing. The support lead adds two conditions: refund and complaint conversations must not get worse, and the 29 conversations on the "must never go wrong" list must still be handled correctly. Nobody wants the app to feel slower either.

Everything currently runs on the large model, with generous context, no caching and the nightly ticket summaries sent one by one. Your job is to find the cheapest configuration that meets all of these conditions, by measurement rather than by opinion, and explain it.

## What you get

From the project files:

- `workload.py`: a week of Kora Assist's traffic (1,200 customer requests across four routes, plus 300 nightly ticket summaries) and `simulate(config)`, which prices and times that week under a configuration and reports cost, p95 latency, quality overall and per route, and any must-pass cases that failed. Prices and speeds are made up but shaped like real price lists: the large model costs 12 times more per token than the small one.
- `BASELINE` in `workload.py`: today's configuration.
- `cost_check.py`: compares your `config.json` with the baseline and checks every condition.

A configuration looks like this:

```json
{
  "routes": {
    "faq": {"model": "small", "top_k": 3, "history_turns": 4, "max_output_tokens": 600},
    "refund": {"model": "cascade", "cascade_threshold": 0.5, "top_k": 3, "history_turns": 4, "max_output_tokens": 600},
    "...": "one entry for each of faq, order_status, refund, complaint"
  },
  "prompt_caching": true,
  "response_cache": true,
  "nightly_batch": true
}
```

| Setting | What it does in the simulation |
|---|---|
| `model` | `large`, `small`, or `cascade` (small first; escalate to large when its confidence is below `cascade_threshold`) |
| `top_k` | How many retrieved chunks (350 tokens each) go into the prompt |
| `history_turns` | How many earlier messages (120 tokens each) go into the prompt |
| `max_output_tokens` | A cap on the reply; a reply cut short of what it needed counts as wrong |
| `prompt_caching` | The 900-token system prompt is billed at the cached price after the first call to each model |
| `response_cache` | A repeated FAQ question is answered from the cache: free and fast |
| `nightly_batch` | The nightly summaries go through the batch interface at half price |

## What you build

1. **`tune.py`**: a script that finds your configuration by measuring. Change one setting at a time, run `simulate`, keep what helps, and print each step's cost and quality. Reading the numbers is the point: which changes are free wins, which trade quality for money, and where the trade stops being worth it.
2. **`config.json`**: the configuration your script found. `python cost_check.py` must show no problems:
   - the week costs at most 35% of the baseline;
   - quality drops by at most 1 point overall and 2 points on any route;
   - every must-pass case is still correct;
   - p95 latency is no worse than the baseline, and no request takes more than 20 seconds.
3. **`REPORT.md`** (about one page) for the finance and support leads:
   - a table of the steps you took and what each did to cost, quality and latency;
   - which savings were free, which cost some quality, and one change you tried and rejected, with the numbers;
   - the risks of your configuration in production (what would make the small model's or the cascade's quality slip, and how you would notice, using Module 5.4);
   - the guards you would add so a runaway client cannot blow the budget (exercise 4).

## Out of scope

Real model calls and real prices. Module 6.3 looks at serving your own models, which changes the cost picture again.

## Hints

- Start with the changes that cannot hurt quality, and measure how much they save before you touch models.
- Trim context per setting, and find the smallest value that loses nothing. Then stop: one step further usually loses a lot.
- Decide the model route by route. The cheapest model that meets that route's condition wins; the same answer is not right for every route.
- A cascade's threshold is a dial between cost and quality. Sweep it.
- Watch latency as well as cost: a cascade that escalates often makes slow requests slower.

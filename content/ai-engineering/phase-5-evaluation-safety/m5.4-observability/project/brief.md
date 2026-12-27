# Project: A Week of Traces, Three Incidents

## The real problem

Kora Home's support assistant handles about 280 conversations a day: refunds, delivery questions and policy questions. Every conversation is traced, with spans for each model call, tool call and knowledge-base search. Nobody has looked at the traces in a week, and the support lead has a feeling that "something got worse around midweek".

You are the on-call AI engineer. Using only the traces, you build the daily view the team should have had, find what went wrong, when it started and what caused it, and prepare an export of the traces that is safe to share with an outside vendor: customers' emails and phone numbers must not leave the company.

## What you get

From the project files:

- `make_traces.py` writes `traces.jsonl`: 2,000 conversations from 4 to 10 January 2027, one JSON object per span. Each span has `trace_id`, `span_id`, `parent_id` (null for the root), `name`, `kind` (`request`, `llm`, `tool` or `retrieval`), `start_ms`, `end_ms` (UTC milliseconds) and `attrs`.
  - Root (`request`) attrs: `route`, `prompt_version`, `user_message`, `reply`, `status` (`ok` or `error`), `feedback` (`up`, `down` or null).
  - `llm`: `model`, `input_tokens`, `output_tokens`, `cost_usd`. `tool`: `tool`, `status`. `retrieval`: `index`, `n_results`.
- `obs_check.py` recomputes everything from `traces.jsonl` and checks your two output files.

Three things went wrong during the week. Each has one cause you can name from the attributes, and a start time.

## What you build

### 1. The analysis (`analyze.py`, writing two files)

**`redacted_export.jsonl`**: every span, same order, with every email address and phone number in any text attribute replaced (for example with `[EMAIL]` and `[PHONE]`). Everything else stays exactly as it was: ids, times, numbers, and order ids such as `K-48213`, which the vendor needs.

**`findings.json`**:

```json
{
  "daily": {
    "2027-01-04": {"traces": 0, "p95_latency_ms": 0, "error_rate": 0.0, "cost_per_trace_usd": 0.0, "thumbs_down_rate": 0.0}
  },
  "incidents": [
    {"signal": "cost_per_trace", "cause": {"prompt_version": "v6"}, "start": "2027-01-05T09:00", "example_traces": ["t00012", "..."]}
  ]
}
```

- Days are UTC dates of the root span's start. `p95_latency_ms` is the root span duration at the 95th percentile, nearest-rank (sort, then take item `ceil(0.95 × n)`). `error_rate` is the share of roots with status `error`. `cost_per_trace_usd` is the total `cost_usd` of the day's `llm` spans divided by the day's traces. `thumbs_down_rate` is `down` votes over all votes.
- Each incident has a `signal` (`cost_per_trace`, `error_rate`, `latency_p95`, `thumbs_down_rate` or `empty_retrieval_rate`), a `cause` with exactly one attribute and value (for example `{"tool": "order_lookup"}`), the `start` hour, and at least 3 `example_traces` that the incident actually hit.

### 2. The write-up (`REPORT.md`, about one page)

- The daily table, and one sentence on what a dashboard of just these five numbers would and would not have shown.
- Each incident: what happened, when it started, the evidence (with one example trace walked through span by span), the likely fix, and the alert that would have caught it within an hour.
- Your redaction approach, one thing it would miss in real data, and how long you would keep raw traces.
- The three most useful attributes to add to every trace, and why.

`python obs_check.py` must show no problems: a clean export, matching daily metrics, all three incidents found with starts within 3 hours, and no false alarms.

## Out of scope

Building a dashboard UI, or an OpenTelemetry pipeline. Plain Python over the file is enough; lessons 1 and 2 show how the same analysis runs in a tracing tool.

## Hints

- Daily numbers alone will show that something moved, not what. Group by an attribute and by the hour.
- Compare each hour with a baseline from the first two days, and ask for the signal to stay high for two hours before you call it an incident. One bad hour is often noise.
- Redact before you analyse anything you will share, and test your patterns on the odd formats too: `+234 803 555 0142`, `08035550142`, `0703-555-0142`.
- An incident's cause is the attribute value whose traces carry the problem. A day's average carries every cause at once.

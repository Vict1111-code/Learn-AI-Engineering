# E05. What did each request cost?

**Scenario.** Kora Home's finance team asks why the assistant's bill doubled. The bill only shows tokens per model per day. The traces know more: every model call is a span with its model and token counts, and every root span says which route the request took. You compute the cost of each span, each trace and each route, and find the most expensive requests to read first. Some prompts are cached, and cached input tokens cost much less.

Only the Python standard library is needed.

**Task.** In `solution.py`. A span is a dict with `trace_id`, `span_id`, `parent_id` (`None` for the root), `kind` and `attrs`. Model spans have `kind == "llm"` and the attributes `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` and, if part of the input was cached, `cached_input_tokens` (part of the input tokens, not extra). `prices` maps a model to `{"input", "cached_input", "output"}` in US dollars per million tokens.

- `span_cost(span, prices)`: `0.0` for any span that is not `"llm"`. Otherwise `((input - cached) × input price + cached × cached price + output × output price) / 1,000,000`, unrounded. Missing token attributes count as 0. Raise `ValueError` for a model with no price, or more cached tokens than input tokens.
- `trace_costs(spans, prices)`: a dict from trace id to the sum of its spans' costs, rounded to 6 places.
- `cost_by(spans, prices, key)`: group the traces by the value of `key` in their **root** span's attributes. For each value return `{"requests": number of traces, "total": ..., "per_request": total / requests}`, money rounded to 6 places, computed from the rounded trace costs.
- `top_traces(spans, prices, n=3)`: the `n` most expensive traces as `(trace_id, cost)`, most expensive first, ties by trace id.

**Why this is a piece of the project.** Cost is one of the project's signals. One of its incidents is a cost incident, and this is how you find the route, the prompt version and the traces behind it.

**What if** the cache stops working after a prompt change? The input tokens stay the same, but `cached_input_tokens` drops to zero and the refund route costs several times more. Cost per request by prompt version shows it within the hour; the token count alone does not.

**What if** a new model appears in the traces that is not in the price table? Raising an error is deliberate. A dashboard that counts an unknown model as free hides exactly the change you need to see.

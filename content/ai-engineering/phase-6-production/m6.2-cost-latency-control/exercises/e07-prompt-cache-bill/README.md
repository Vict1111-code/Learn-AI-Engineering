# E07. What prompt caching really saves

**Scenario.** Kora's support route sends the same 1,200-token system prompt and 800 tokens of tool descriptions on every request, then the customer's question. The provider's prompt cache should make those 2,000 tokens cost a tenth of the price after the first request. But the bill shows almost no cached tokens. Kelechi finds why: the first line of the prompt is `Current time: 14:03:27`. The cache only reuses a prompt's **beginning** when it matches exactly, so a timestamp at the top makes every request look new. You build a small simulator of the cache to show the team, and the fix.

Only the Python standard library is needed.

**Task.** In `solution.py`. A prompt is a list of blocks `(text, tokens)`. Prices are dollars per million tokens: `{"input", "cached_input", "output"}`.

- `stable_first(blocks, is_volatile)`: return a new list with every block for which `is_volatile(block)` is false first, then the volatile ones, each group keeping its order.
- `simulate(requests, prices, ttl=300)`: `requests` is a list, in time order, of `{"t": seconds, "blocks": [...], "output_tokens": n}`.
  - The cache remembers **prefixes** of block texts: after a request with blocks A, B, C, the prefixes (A), (A, B) and (A, B, C) are all in it, each with the time `t` of that request as its last use.
  - For each request, find the **longest** prefix of its block texts that is in the cache and was last used at most `ttl` seconds before `t`. The tokens of those blocks are cached input; the rest of the input is normal input. Then store all of the request's prefixes with time `t` (this also refreshes the ones that were hit).
  - The cost of a request is `(cached × cached_input + other input × input + output_tokens × output) / 1,000,000`.
  - Return `{"cached_tokens": [per request], "cost": total rounded to 6 places, "cached_share": cached input tokens / all input tokens, rounded to 3 places (0.0 if there are none)}`.

**Why this is a piece of the project.** The project's first free win is caching. Its `config.json` can move the volatile parts of the prompt to the end; this simulator shows you, before you change it, how much of the input will be read from the cache and what that does to the week's bill.

**What if** the provider also charges more for the first time a prefix is written to the cache, as some do (for example 1.25 times the input price)? Then caching a prefix that is used once costs more than not caching it. Caching pays off when the same beginning comes back many times within the cache's lifetime, which is why busy routes gain the most.

**What if** each tenant has its own instructions as well? Order the blocks from "the same for everybody" to "different every time": the shared rules and tools first, then the tenant's own policy, then the conversation and the question. Every tenant's requests then reuse the shared beginning, and each tenant's busy hours also reuse its own part. Put the tenant's policy first and no two tenants ever share a cached token.

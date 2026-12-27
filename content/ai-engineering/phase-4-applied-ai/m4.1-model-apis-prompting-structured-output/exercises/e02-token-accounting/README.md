# E02. Count tokens and money the same way for every provider

**Scenario.** Your app uses two providers. Each response reports its token usage, but in a different shape. OpenAI counts cached tokens **inside** the input count; Anthropic reports the tokens read from and written to its cache **next to** the input count. Your monthly bill and your dashboards must agree, so you bring every usage report into one form before you add anything up.

Only the Python standard library is needed.

**Task.** The common form is a dictionary `{"input", "cache_read", "cache_write", "output"}` where `input` means input tokens that were neither read from nor written to a cache.

- `normalize_usage(provider, usage)`:
  - `"openai_responses"`: `input_tokens` (cached tokens included), `input_tokens_details.cached_tokens`, `output_tokens`. Either details field may be missing.
  - `"openai_chat"`: `prompt_tokens` (cached tokens included), `prompt_tokens_details.cached_tokens`, `completion_tokens`.
  - `"anthropic"`: `input_tokens` (cached tokens **not** included), `cache_read_input_tokens`, `cache_creation_input_tokens`, `output_tokens`. The cache fields may be missing or `None`.
  - Any other provider raises `ValueError`.
- `cost(usage, prices)`: `prices` gives US dollars per million tokens for `input`, `cache_read`, `cache_write` and `output`. A missing price counts as the `input` price for `cache_read` and `cache_write`.
- `Ledger`: `add(label, provider, usage)` records one call under a label such as a prompt version. `totals()` gives the summed common form. `cache_hit_rate()` gives `cache_read / (input + cache_read + cache_write)`, or 0.0 with no input. `by_label(prices)` returns `{label: {"calls": n, "tokens": total tokens, "cost": dollars}}`.

**What if** you added OpenAI's `input_tokens` and its `cached_tokens` as if they were separate, the way Anthropic reports them? You would count every cached token twice, and your report would say caching made things more expensive. Write down for each provider which numbers contain which.

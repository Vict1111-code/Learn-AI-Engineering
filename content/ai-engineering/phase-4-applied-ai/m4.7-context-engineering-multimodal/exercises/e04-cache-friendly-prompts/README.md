# E04. Cache-friendly prompts: find what breaks the cache and what it costs

**Scenario.** Your contract assistant answers many questions about the same long contract, but the bill shows almost no cached input. You suspect the prompt builder puts something that changes on every call (a timestamp, a request id) near the start. You write a small analyser that replays a sequence of prompts the way a prefix cache sees them, reports the cached tokens and cost of each call, finds where consecutive prompts first differ, and fixes the order by moving changing blocks to the end.

Only the Python standard library is needed. A prompt is a list of blocks; each block is a dict with `text` and `tokens`.

**Task.** In `solution.py`:

- `common_prefix(a, b)`: the number of leading blocks that are identical (same `text`) in prompts `a` and `b`.
- `cache_report(prompts, min_tokens=512, read=0.1, write=1.25)`: replay the prompts in order. Prices are multiples of the normal input price per token. For each prompt `i`:
  - `total` is the sum of its blocks' tokens;
  - `cached` is the tokens of the blocks it shares as a prefix with prompt `i - 1` (0 for the first prompt), but only if that shared prefix is at least `min_tokens`; otherwise 0;
  - if `total >= min_tokens`, the rest is written to the cache: `cost = cached * read + (total - cached) * write`; otherwise nothing is cached or written: `cached = 0` and `cost = total`;
  - record `{"total", "cached", "cost"}` with `cost` rounded to 2 places.
  Return `{"calls": [...], "total_cost": <rounded to 2>, "uncached_cost": <sum of all totals>}`.
- `first_breaks(prompts)`: for each prompt after the first, the `text` of the first block that differs from the previous prompt at the same position, or `None` when one prompt is a prefix of the other. Return the list.
- `move_volatile_last(prompt, is_volatile)`: return a new prompt with the blocks for which `is_volatile(block)` is true moved to the end, keeping the relative order of both groups.

**What if** the assistant summarised and rewrote the conversation history on every call? Each rewrite changes the blocks after the stable prefix, so caching still works for the system prompt and the contract, but not for the history. That trade-off is why compaction (E02) should happen rarely and in one step, not a little on every call.

# E06. The cache bill: prefixes that expire, and which cache time to buy

**Scenario.** Your claims assistant sends the same 6,000-token prefix (system prompt and policy) with every question, and adjusters ask questions in bursts: five in two minutes, then nothing for twenty minutes while they phone a customer. A cached prefix lives only a few minutes after its last use, so some of those bursts start cold and pay for a cache write again. Providers also sell a longer cache time at a higher write price (at the time of writing, Anthropic charges 1.25 times the input price to write a 5-minute cache and 2 times for a 1-hour cache, and each use refreshes the time). You write the bill calculator that replays a day of calls and tells the team which cache time is cheaper for their real pattern.

Only the Python standard library is needed. Prices are multiples of the normal input price per token, as in lesson 2.

**Task.** A call is a dict: `t` (seconds since the start of the day, calls are given in time order), `prefix` (a name for the cacheable prefix, such as `"policy-v3"`), `prefix_tokens` and `tail_tokens` (the part after the prefix: notes, thread, question).

- `bill(calls, ttl=300, write=1.25, read=0.1, min_tokens=1024)`: replay the calls. The cache remembers, for each prefix name, the time it was **last used** (written or read). For each call:
  - a **hit** when the prefix is in the cache and `t - last_used <= ttl`: cost `prefix_tokens * read + tail_tokens`; the last use becomes `t`;
  - otherwise a **miss**. If `prefix_tokens >= min_tokens`, the prefix is written: cost `prefix_tokens * write + tail_tokens`, and the last use becomes `t`. If it is too short to cache, cost `prefix_tokens + tail_tokens` and nothing is stored.
  - Return `{"calls": [{"hit": bool, "cost": float}, ...], "total": float, "hit_rate": float}`, each cost and the total rounded to 2 places, the hit rate (hits divided by calls, 0.0 for no calls) rounded to 3.
- `baseline(calls)`: the cost with no caching at all: the sum of `prefix_tokens + tail_tokens`, as a float.
- `cheapest(calls, options, min_tokens=1024)`: `options` maps a name to `(ttl, write)`, all with `read=0.1`. Return `(name, total)` for the option with the lowest total; on a tie, the first in the dict's order.

**Why this is a piece of the project.** `context_audit.py` asks for a cache hit rate of at least 50 percent after the first call per claim, and the REPORT asks for the cost per claim. This calculator predicts both from a log of call times before you spend money, and it explains a low hit rate that the order of the prompt cannot explain.

**What if** the assistant is used once every ten minutes, all day? With a five-minute cache, every call is a miss and pays 1.25 times for the prefix, which is **more** than no caching at all. Caching is not free: it pays off only when calls come close enough together, or with a longer cache time.

**What if** the policy changes at noon to `"policy-v4"`? The new name has no cache, so the first call after noon is a miss, as it should be. Give prefixes a version in their name, and the bill explains itself.

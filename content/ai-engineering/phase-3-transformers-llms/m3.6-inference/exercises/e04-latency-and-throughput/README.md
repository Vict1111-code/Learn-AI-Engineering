# E04. Latency against throughput
**Scenario.** Two people ask about the same server. The product manager wants to know how fast *one* user sees an answer. The finance team wants to know how many users one GPU can serve. These are different numbers, and they pull in opposite directions: putting more requests into one batch serves more users, and makes each of them wait a little longer. You write the tools that measure both, and find the batch size that keeps both sides happy.

Only the Python standard library is needed.

**Words.** **Time to first token** (TTFT): from sending the request until the first token arrives. It is mostly the prefill. **Time per output token** (TPOT): the average gap between the following tokens, which is the decode. **Throughput**: output tokens per second for the whole server.

**Task.**

- `percentile(values, q)`: `q` from 0 to 100. Sort the values, take the position `q / 100 · (n − 1)`, and interpolate linearly between the two neighbours. Raise `ValueError` for an empty list.
- `summarize(requests)`: each request is a dictionary with `sent`, `first_token` and `done` in seconds, and `output_tokens`. Returns a dictionary with `ttft_p50`, `ttft_p95`, `tpot_mean` (the mean over requests of `(done − first_token) / (output_tokens − 1)`, leaving out requests with a single token), and `throughput` (all output tokens divided by the time from the first `sent` to the last `done`).
- `step_ms(batch, base_ms, per_sequence_ms)`: a simple model of one decode step: `base_ms + per_sequence_ms · batch`. The base is the time to read all weights from memory once, and it is paid once per step, however many sequences share it.
- `tokens_per_second(batch, base_ms, per_sequence_ms)`: one token per sequence per step.
- `best_batch(base_ms, per_sequence_ms, max_step_ms, max_batch)`: the largest batch from 1 to `max_batch` whose step takes at most `max_step_ms`. Returns 0 if not even 1 fits.
- `max_batch_by_memory(gpu_bytes, weight_bytes, kv_bytes_per_token, context, reserve=0.1)`: keep a share `reserve` of the memory free, subtract the weights, and divide the rest by the cache of one full sequence. A whole number, never below 0.

**What if** you report only the mean TTFT? One request that waited 30 seconds behind a long prompt hides among 99 fast ones. The p95 does not let it hide.

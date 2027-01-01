# E07. Prefill, decode, and which one you are waiting for

**Scenario.** Kora's assistant answers most questions in about 3 seconds, but the "summarise this 40-page warranty" feature takes long to **start**, and a colleague wants to buy a GPU with twice the compute to fix everything. Lesson 3 says the two phases of generation have different limits: **prefill** (reading the prompt) is limited by compute, and **decode** (writing the reply, one token per step) by memory bandwidth, because every step reads all the weights. You write the first-order model from lesson 3, use it to see which number a long prompt moves and which a big batch moves, and find the batch size at which decode stops being limited by memory.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`. Times are in seconds unless the name says `_ms`.

- `prefill_seconds(params, prompt_tokens, effective_flops)`: `2 × params × prompt_tokens ÷ effective_flops` (about two operations per parameter per token).
- `decode_step_seconds(weight_bytes, kv_bytes_per_token, batch, context_tokens, bandwidth, overhead=0.003)`: one decode step reads all the weights once and the KV cache of every sequence in the batch: `(weight_bytes + batch × context_tokens × kv_bytes_per_token) ÷ bandwidth + overhead`.
- `request_times(prompt_tokens, output_tokens, model, gpu, batch=1)`, where `model = {"params", "weight_bytes", "kv_bytes_per_token"}` and `gpu = {"effective_flops", "bandwidth", "overhead"}` (overhead 0.003 if missing). Use `prompt_tokens + output_tokens` as the context of every sequence in the batch (the worst case). Return:
  - `"ttft_ms"`: prefill plus one decode step;
  - `"tpot_ms"`: one decode step (time per output token);
  - `"total_ms"`: prefill plus `output_tokens` decode steps;
  - `"gpu_tokens_per_s"`: tokens the whole GPU produces per second, `batch ÷ step`, rounded to a whole number.
  The three times are in milliseconds, rounded to 1 place.
- `decode_bound(params, weight_bytes, batch, effective_flops, bandwidth)`: for one decode step of `batch` sequences, the compute time is `2 × params × batch ÷ effective_flops` and the time to read the weights is `weight_bytes ÷ bandwidth`. Return `"memory"` if reading takes at least as long as computing, else `"compute"`.
- `crossover_batch(params, weight_bytes, effective_flops, bandwidth)`: the batch size at which the two are equal, rounded up: `ceil(weight_bytes × effective_flops ÷ (bandwidth × 2 × params))`.

**Why this is a piece of the project.** The project's `serving_sim.py` uses exactly this model to check your plan. Writing it yourself tells you which knob moves which target: the prompt length moves TTFT, the batch size moves throughput and TPOT, and neither is fixed by buying compute alone.

**What if** you bought the GPU with twice the compute and the same memory bandwidth? Prefill would be twice as fast, so long prompts would start sooner. But every user's reply would come out at the same speed as before, because decode waits for memory, not for arithmetic. For a chat service, bandwidth is usually the number to compare.

**What if** the weights are in 4 bits? Each step reads a quarter of the bytes, so decode gets faster, and decode becomes limited by compute at a batch a quarter as large (50 instead of 200 here). That is one reason quantized models gain most at small and medium batch sizes.

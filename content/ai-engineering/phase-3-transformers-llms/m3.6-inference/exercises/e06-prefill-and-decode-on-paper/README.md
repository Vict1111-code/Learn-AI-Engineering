# E06. Prefill and decode on paper

**Scenario.** Before renting GPUs for a Hausa-language assistant, Musa wants to know roughly how fast a 7-billion-parameter model will answer on one card. Musa does not need a benchmark yet, only a back-of-the-envelope model that every inference engineer carries in their head: **prefill** is limited by arithmetic, **decode** by how fast the weights can be read from memory. You write that model, and find the batch size where decode stops being "free".

Only the Python standard library is needed. A GPU is a dictionary `{"flops": peak FLOPs per second, "bandwidth": bytes per second}`. `mfu` is the share of the peak that the code really reaches (0.5 is a good kernel).

**Task.**

- `prefill_seconds(params, prompt_tokens, gpu, mfu=0.5)`: a forward pass costs about `2 · params` FLOPs per token. So prefill takes `2 · params · prompt_tokens / (gpu["flops"] · mfu)`.
- `decode_step_seconds(params, bytes_per_param, gpu, batch=1, mfu=0.5)`: one decode step makes one new token for each of `batch` sequences. It must read all weights once, `params · bytes_per_param / bandwidth`, and calculate `2 · params · batch / (flops · mfu)`. The two overlap, so the step takes the **larger** of the two.
- `bound(params, bytes_per_param, gpu, batch=1, mfu=0.5)`: `"memory"` if reading the weights takes longer than the arithmetic in a decode step, otherwise `"compute"`.
- `request_seconds(params, bytes_per_param, gpu, prompt_tokens, output_tokens, batch=1, mfu=0.5)`: a tuple `(ttft, total)`. The time to first token is the prefill plus one decode step. The total is the prefill plus `output_tokens` decode steps.
- `crossover_batch(bytes_per_param, gpu, mfu=0.5)`: the smallest whole batch at which a decode step becomes compute-bound. It does not depend on the size of the model: `params` cancels out.

Leave out the cache, the attention over the prompt and the time between steps. The point is the two regimes, not the last 20 %.

**Why this is a piece of the project.** In the project you measure prefill and decode on your GPT. This model tells you what to expect before you measure, so that a strange number stands out.

**What if** you quantize the weights from 2 bytes to 1? Decode is memory-bound, so it gets almost twice as fast. Prefill hardly changes, because it was limited by arithmetic. That is why quantization is sold as "faster generation", not "faster reading".

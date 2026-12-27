# E02. Static batching versus continuous batching

**Scenario.** A GPU generates one token for every sequence in its batch at each step, so bigger batches mean more tokens per second. But replies have very different lengths. With **static batching**, a batch starts together and the GPU waits for its longest reply before starting the next batch, while finished slots sit idle. With **continuous batching** (used by vLLM, TGI, SGLang and others), a new request takes a slot as soon as one frees up. You simulate both and compare.

Only the Python standard library is needed.

**Task.** In `solution.py`. All requests are waiting at step 0, in the order given; `lengths[i]` is how many output tokens request `i` needs (one per step). `batch_size` is the number of slots.

- `static_batching(lengths, batch_size)`: take the requests in groups of `batch_size`, in order. Each group runs until its longest request finishes; then the next group starts. A request finishes at the step its last token is produced (a request of length 3 started at step 0 finishes at step 3).
- `continuous_batching(lengths, batch_size)`: start with the first `batch_size` requests. Whenever a request finishes at step `t`, the next waiting request takes its slot and produces its first token in step `t + 1` (so with length 2 it finishes at `t + 2`). Fill freed slots in order.
- Both return `{"finish": [...], "steps": total_steps, "mean_latency": ..., "utilization": ...}` where `finish[i]` is request `i`'s finish step, `steps` is when the last request finishes, `mean_latency` is the mean finish step rounded to 2 places, and `utilization` is the share of slot-steps that produced a token (`sum(lengths) / (batch_size * steps)`) rounded to 3 places.

**What if** one request in every batch asks for a 2,000-token reply? With static batching, every other request in that batch waits for it, and the GPU produces one token per step for most of that time. Continuous batching keeps the other slots busy.

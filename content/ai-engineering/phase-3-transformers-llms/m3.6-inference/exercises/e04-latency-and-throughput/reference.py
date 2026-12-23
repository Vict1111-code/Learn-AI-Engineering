import math


def percentile(values, q):
    if not values:
        raise ValueError("no values")
    v = sorted(values)
    pos = q / 100 * (len(v) - 1)
    low = math.floor(pos)
    high = min(low + 1, len(v) - 1)
    return v[low] + (v[high] - v[low]) * (pos - low)


def summarize(requests):
    ttft = [r["first_token"] - r["sent"] for r in requests]
    gaps = [(r["done"] - r["first_token"]) / (r["output_tokens"] - 1) for r in requests if r["output_tokens"] > 1]
    span = max(r["done"] for r in requests) - min(r["sent"] for r in requests)
    return {
        "ttft_p50": percentile(ttft, 50),
        "ttft_p95": percentile(ttft, 95),
        "tpot_mean": sum(gaps) / len(gaps),
        "throughput": sum(r["output_tokens"] for r in requests) / span,
    }


def step_ms(batch, base_ms, per_sequence_ms):
    return base_ms + per_sequence_ms * batch


def tokens_per_second(batch, base_ms, per_sequence_ms):
    return batch / step_ms(batch, base_ms, per_sequence_ms) * 1000


def best_batch(base_ms, per_sequence_ms, max_step_ms, max_batch):
    fitting = [b for b in range(1, max_batch + 1) if step_ms(b, base_ms, per_sequence_ms) <= max_step_ms]
    return max(fitting, default=0)


def max_batch_by_memory(gpu_bytes, weight_bytes, kv_bytes_per_token, context, reserve=0.1):
    free = gpu_bytes * (1 - reserve) - weight_bytes
    return max(0, int(free // (kv_bytes_per_token * context)))

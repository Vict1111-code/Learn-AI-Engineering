import math


def prefill_seconds(params, prompt_tokens, effective_flops):
    return 2 * params * prompt_tokens / effective_flops


def decode_step_seconds(weight_bytes, kv_bytes_per_token, batch, context_tokens, bandwidth, overhead=0.003):
    return (weight_bytes + batch * context_tokens * kv_bytes_per_token) / bandwidth + overhead


def request_times(prompt_tokens, output_tokens, model, gpu, batch=1):
    prefill = prefill_seconds(model["params"], prompt_tokens, gpu["effective_flops"])
    step = decode_step_seconds(model["weight_bytes"], model["kv_bytes_per_token"], batch,
                               prompt_tokens + output_tokens, gpu["bandwidth"], gpu.get("overhead", 0.003))
    return {"ttft_ms": round((prefill + step) * 1000, 1), "tpot_ms": round(step * 1000, 1),
            "total_ms": round((prefill + output_tokens * step) * 1000, 1),
            "gpu_tokens_per_s": round(batch / step)}


def decode_bound(params, weight_bytes, batch, effective_flops, bandwidth):
    compute = 2 * params * batch / effective_flops
    memory = weight_bytes / bandwidth
    return "memory" if memory >= compute else "compute"


def crossover_batch(params, weight_bytes, effective_flops, bandwidth):
    return math.ceil(weight_bytes * effective_flops / (bandwidth * 2 * params))

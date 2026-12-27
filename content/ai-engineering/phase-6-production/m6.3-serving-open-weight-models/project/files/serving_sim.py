"""A small model of LLM serving: memory, throughput and latency for a model on a GPU, and what it costs.

The shapes of the models are like real 3B, 8B and 70B open-weight models with grouped-query attention. GPU numbers and
prices are illustrative, rounded from public spec sheets and cloud price lists; check current ones before you buy.
The decode model is the usual first approximation: each step reads every weight once plus the KV cache of every
sequence in the batch, so it is limited by memory bandwidth. Prefill is limited by compute. Standard library only.
"""
import math

GPUS = {
    #           memory GB, bandwidth GB/s, dense bf16 TFLOPS, dollars per hour
    "L4":      {"memory_gb": 24, "bandwidth_gbs": 300, "tflops": 120, "hourly": 0.80},
    "A100-80": {"memory_gb": 80, "bandwidth_gbs": 2000, "tflops": 312, "hourly": 2.50},
    "H100-80": {"memory_gb": 80, "bandwidth_gbs": 3350, "tflops": 990, "hourly": 4.50},
}
MODELS = {
    "open-3b":  {"params": 3.2e9, "layers": 28, "kv_heads": 8, "head_dim": 128},
    "open-8b":  {"params": 8.0e9, "layers": 32, "kv_heads": 8, "head_dim": 128},
    "open-70b": {"params": 70.6e9, "layers": 80, "kv_heads": 8, "head_dim": 128},
}
BYTES_PER_PARAM = {"bf16": 2.0, "int8": 1.05, "int4": 0.55}   # int8 and int4 include their scales
KV_BYTES = 2                                                 # the KV cache stays in 16-bit
QUALITY = {  # score on Kora's support eval set (higher is better), measured per model and precision
    ("open-3b", "bf16"): 74.0, ("open-3b", "int8"): 73.6, ("open-3b", "int4"): 70.1,
    ("open-8b", "bf16"): 83.0, ("open-8b", "int8"): 82.7, ("open-8b", "int4"): 80.4,
    ("open-70b", "bf16"): 90.1, ("open-70b", "int8"): 89.9, ("open-70b", "int4"): 88.8,
}
TP_EFFICIENCY = {1: 1.0, 2: 0.9, 4: 0.85, 8: 0.8}           # splitting a model over GPUs costs some speed
MEMORY_USABLE = 0.9                                          # leave room for activations and the runtime
STEP_OVERHEAD_S = 0.003                                      # scheduling and kernel launches per decode step
PREFILL_EFFICIENCY = 0.4                                     # share of peak FLOPS reached in prefill
HOURS_PER_MONTH = 730

TRAFFIC = {
    "peak_rps": 12.0,          # requests per second at the busiest hour
    "average_rps": 4.0,
    "input_tokens": 1200,      # average prompt length (system prompt, history, retrieved chunks)
    "output_tokens": 250,      # average reply length
    "p95_output_tokens": 600,
    "headroom": 1.3,           # plan capacity for 30% above peak
}
SLO = {"ttft_s": 1.0, "tpot_s": 0.04, "p95_e2e_s": 25.0, "quality": 82.0}
API_PRICE = {"input": 0.60, "output": 2.40}   # dollars per million tokens for a hosted model of similar quality


def weight_bytes(model, precision):
    return MODELS[model]["params"] * BYTES_PER_PARAM[precision]


def kv_bytes_per_token(model):
    m = MODELS[model]
    return 2 * m["layers"] * m["kv_heads"] * m["head_dim"] * KV_BYTES     # keys and values, every layer


def max_batch(model, precision, gpu, gpus_per_replica):
    """How many sequences of average length fit in memory beside the weights."""
    usable = GPUS[gpu]["memory_gb"] * 1e9 * gpus_per_replica * MEMORY_USABLE
    free = usable - weight_bytes(model, precision)
    ctx = TRAFFIC["input_tokens"] + TRAFFIC["output_tokens"]
    return max(0, int(free // (ctx * kv_bytes_per_token(model))))


def step_seconds(model, precision, gpu, gpus_per_replica, batch):
    """Time for one decode step: read the weights once and every sequence's KV cache."""
    bw = GPUS[gpu]["bandwidth_gbs"] * 1e9 * gpus_per_replica * TP_EFFICIENCY[gpus_per_replica]
    ctx = TRAFFIC["input_tokens"] + TRAFFIC["output_tokens"] / 2
    read = weight_bytes(model, precision) + batch * ctx * kv_bytes_per_token(model)
    return read / bw + STEP_OVERHEAD_S


def prefill_seconds(model, gpu, gpus_per_replica):
    flops = GPUS[gpu]["tflops"] * 1e12 * gpus_per_replica * TP_EFFICIENCY[gpus_per_replica] * PREFILL_EFFICIENCY
    return 2 * MODELS[model]["params"] * TRAFFIC["input_tokens"] / flops


def evaluate(plan):
    """Everything the checker needs to know about a plan."""
    model, precision, gpu = plan["model"], plan["precision"], plan["gpu"]
    n, batch, replicas = plan["gpus_per_replica"], plan["max_batch"], plan["replicas"]
    step = step_seconds(model, precision, gpu, n, batch)
    prefill = prefill_seconds(model, gpu, n)
    gpu_seconds_per_request = prefill + TRAFFIC["output_tokens"] * step / batch
    capacity_rps = replicas / gpu_seconds_per_request
    monthly = replicas * n * GPUS[gpu]["hourly"] * HOURS_PER_MONTH
    requests = TRAFFIC["average_rps"] * 3600 * HOURS_PER_MONTH
    api = requests * (TRAFFIC["input_tokens"] * API_PRICE["input"] + TRAFFIC["output_tokens"] * API_PRICE["output"]) / 1e6
    return {
        "weights_gb": round(weight_bytes(model, precision) / 1e9, 1),
        "kv_mb_per_token": round(kv_bytes_per_token(model) / 1e6, 3),
        "memory_max_batch": max_batch(model, precision, gpu, n),
        "ttft_s": round(prefill + step, 3),
        "tpot_s": round(step, 4),
        "p95_e2e_s": round(prefill + TRAFFIC["p95_output_tokens"] * step, 2),
        "capacity_rps": round(capacity_rps, 2),
        "needed_rps": round(TRAFFIC["peak_rps"] * TRAFFIC["headroom"], 2),
        "quality": QUALITY[(model, precision)],
        "monthly_cost": round(monthly, 2),
        "api_monthly_cost": round(api, 2),
    }


def feasible(plan):
    """The list of conditions a plan breaks (empty if none)."""
    e = evaluate(plan)
    broken = []
    if plan["max_batch"] < 1 or plan["max_batch"] > e["memory_max_batch"]:
        broken.append(f"max_batch {plan['max_batch']} does not fit in memory (limit {e['memory_max_batch']})")
    if e["quality"] < SLO["quality"]:
        broken.append(f"quality {e['quality']} below {SLO['quality']}")
    if e["ttft_s"] > SLO["ttft_s"]:
        broken.append(f"time to first token {e['ttft_s']}s over {SLO['ttft_s']}s")
    if e["tpot_s"] > SLO["tpot_s"]:
        broken.append(f"time per output token {e['tpot_s']}s over {SLO['tpot_s']}s")
    if e["p95_e2e_s"] > SLO["p95_e2e_s"]:
        broken.append(f"p95 end-to-end {e['p95_e2e_s']}s over {SLO['p95_e2e_s']}s")
    if e["capacity_rps"] < e["needed_rps"]:
        broken.append(f"capacity {e['capacity_rps']} req/s below the {e['needed_rps']} needed")
    return broken


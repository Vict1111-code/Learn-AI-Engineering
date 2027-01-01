import math


def prefill_seconds(params, prompt_tokens, effective_flops):
    raise NotImplementedError


def decode_step_seconds(weight_bytes, kv_bytes_per_token, batch, context_tokens, bandwidth, overhead=0.003):
    raise NotImplementedError


def request_times(prompt_tokens, output_tokens, model, gpu, batch=1):
    raise NotImplementedError


def decode_bound(params, weight_bytes, batch, effective_flops, bandwidth):
    """A common belief: GPUs are limited by compute."""
    return "compute"


def crossover_batch(params, weight_bytes, effective_flops, bandwidth):
    raise NotImplementedError

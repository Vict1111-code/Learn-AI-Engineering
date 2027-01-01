import math


def prefill_seconds(params, prompt_tokens, gpu, mfu=0.5):
    return 2 * params * prompt_tokens / (gpu["flops"] * mfu)


def _parts(params, bytes_per_param, gpu, batch, mfu):
    return params * bytes_per_param / gpu["bandwidth"], 2 * params * batch / (gpu["flops"] * mfu)


def decode_step_seconds(params, bytes_per_param, gpu, batch=1, mfu=0.5):
    return max(_parts(params, bytes_per_param, gpu, batch, mfu))


def bound(params, bytes_per_param, gpu, batch=1, mfu=0.5):
    memory, compute = _parts(params, bytes_per_param, gpu, batch, mfu)
    return "memory" if memory > compute else "compute"


def request_seconds(params, bytes_per_param, gpu, prompt_tokens, output_tokens, batch=1, mfu=0.5):
    prefill = prefill_seconds(params, prompt_tokens, gpu, mfu)
    step = decode_step_seconds(params, bytes_per_param, gpu, batch, mfu)
    return prefill + step, prefill + output_tokens * step


def crossover_batch(bytes_per_param, gpu, mfu=0.5):
    return math.ceil(bytes_per_param * gpu["flops"] * mfu / (2 * gpu["bandwidth"]))

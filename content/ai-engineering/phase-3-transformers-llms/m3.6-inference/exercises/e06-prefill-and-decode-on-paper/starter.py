import math


def prefill_seconds(params, prompt_tokens, gpu, mfu=0.5):
    raise NotImplementedError


def decode_step_seconds(params, bytes_per_param, gpu, batch=1, mfu=0.5):
    raise NotImplementedError


def bound(params, bytes_per_param, gpu, batch=1, mfu=0.5):
    raise NotImplementedError


def request_seconds(params, bytes_per_param, gpu, prompt_tokens, output_tokens, batch=1, mfu=0.5):
    """(time to first token, total time) in seconds."""
    raise NotImplementedError


def crossover_batch(bytes_per_param, gpu, mfu=0.5):
    raise NotImplementedError

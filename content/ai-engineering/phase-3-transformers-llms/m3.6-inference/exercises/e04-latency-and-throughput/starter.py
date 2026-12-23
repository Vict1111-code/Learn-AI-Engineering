import math


def percentile(values, q):
    raise NotImplementedError


def summarize(requests):
    raise NotImplementedError


def step_ms(batch, base_ms, per_sequence_ms):
    raise NotImplementedError


def tokens_per_second(batch, base_ms, per_sequence_ms):
    raise NotImplementedError


def best_batch(base_ms, per_sequence_ms, max_step_ms, max_batch):
    raise NotImplementedError


def max_batch_by_memory(gpu_bytes, weight_bytes, kv_bytes_per_token, context, reserve=0.1):
    raise NotImplementedError

import math


def hidden_size(d, multiple=256):
    raise NotImplementedError


def parameters(d, layers, vocab, tied=True):
    raise NotImplementedError


def training_flops(n, tokens):
    raise NotImplementedError


def attention_flops(layers, context, d, tokens):
    raise NotImplementedError


def gpu_hours(flops, peak, utilization):
    raise NotImplementedError


def training_memory_gb(n):
    raise NotImplementedError


def compute_optimal(flops):
    raise NotImplementedError

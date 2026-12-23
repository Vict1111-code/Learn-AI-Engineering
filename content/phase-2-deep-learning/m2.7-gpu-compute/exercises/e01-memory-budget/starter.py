def weight_bytes(params, dtype):
    raise NotImplementedError


def training_budget(params, activations_per_example, batch, optimizer, mixed=False):
    raise NotImplementedError


def largest_batch(memory, params, activations_per_example, optimizer, mixed=False, reserve=0.1):
    raise NotImplementedError


def inference_bytes(params, dtype):
    raise NotImplementedError


def human(n):
    raise NotImplementedError

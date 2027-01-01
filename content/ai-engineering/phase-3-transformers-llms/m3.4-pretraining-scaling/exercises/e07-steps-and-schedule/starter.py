import math


def tokens_per_step(batch, context, accumulation=1, gpus=1):
    raise NotImplementedError


def steps_for(tokens, batch, context, accumulation=1, gpus=1):
    raise NotImplementedError


def learning_rate(step, steps, top, warmup, low=0.1):
    raise NotImplementedError


def schedule_table(steps, top, warmup, points=5, low=0.1):
    raise NotImplementedError


def epochs(tokens, dataset_tokens):
    raise NotImplementedError

import math


def tokens_per_step(batch, context, accumulation=1, gpus=1):
    return batch * context * accumulation * gpus


def steps_for(tokens, batch, context, accumulation=1, gpus=1):
    per = tokens_per_step(batch, context, accumulation, gpus)
    return -(-tokens // per)


def learning_rate(step, steps, top, warmup, low=0.1):
    if warmup >= steps:
        raise ValueError("the warm-up must be shorter than the run")
    if step < warmup:
        return top * (step + 1) / warmup
    if step >= steps:
        return low * top
    done = (step - warmup) / (steps - warmup)
    return low * top + (1 - low) * top * 0.5 * (1 + math.cos(math.pi * done))


def schedule_table(steps, top, warmup, points=5, low=0.1):
    if points < 2:
        raise ValueError("need at least two points")
    at = [round(i * (steps - 1) / (points - 1)) for i in range(points)]
    return [(s, learning_rate(s, steps, top, warmup, low)) for s in at]


def epochs(tokens, dataset_tokens):
    return tokens / dataset_tokens

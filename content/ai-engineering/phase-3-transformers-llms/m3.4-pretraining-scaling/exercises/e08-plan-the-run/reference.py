import math


def budget_flops(gpu_hours, peak, utilization):
    if not 0 < utilization <= 1:
        raise ValueError("utilization must be in (0, 1]")
    return gpu_hours * 3600 * peak * utilization


def chinchilla_plan(flops, tokens_per_param=20):
    n = math.sqrt(flops / (6 * tokens_per_param))
    return n, tokens_per_param * n


def gpu_hours_for(n, tokens, peak, utilization):
    return 6 * n * tokens / (peak * utilization) / 3600


def days(gpu_hours, gpus):
    return gpu_hours / gpus / 24


def cost(gpu_hours, price_per_gpu_hour):
    return gpu_hours * price_per_gpu_hour


def tokens_per_param(n, tokens):
    return tokens / n


def plan_sheet(gpu_hours, gpus, peak, utilization, price_per_gpu_hour, tokens_per_param=20):
    flops = budget_flops(gpu_hours, peak, utilization)
    n, tokens = chinchilla_plan(flops, tokens_per_param)
    return {"flops": flops, "params": n, "tokens": tokens, "days": days(gpu_hours, gpus),
            "cost": cost(gpu_hours, price_per_gpu_hour)}

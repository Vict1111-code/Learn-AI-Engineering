import math


def budget_flops(gpu_hours, peak, utilization):
    raise NotImplementedError


def chinchilla_plan(flops, tokens_per_param=20):
    raise NotImplementedError


def gpu_hours_for(n, tokens, peak, utilization):
    raise NotImplementedError


def days(gpu_hours, gpus):
    raise NotImplementedError


def cost(gpu_hours, price_per_gpu_hour):
    raise NotImplementedError


def tokens_per_param(n, tokens):
    raise NotImplementedError


def plan_sheet(gpu_hours, gpus, peak, utilization, price_per_gpu_hour, tokens_per_param=20):
    raise NotImplementedError

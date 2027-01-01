def gpu_hours(flops, peak, mfu):
    raise NotImplementedError


def days(flops, gpus, peak, mfu):
    raise NotImplementedError


def implied_mfu(params, tokens, gpus, days_used, peak):
    raise NotImplementedError


def plausible(params, tokens, gpus, days_used, peak, low=0.2, high=0.7):
    raise NotImplementedError


def cost(flops, peak, mfu, price_per_gpu_hour):
    raise NotImplementedError

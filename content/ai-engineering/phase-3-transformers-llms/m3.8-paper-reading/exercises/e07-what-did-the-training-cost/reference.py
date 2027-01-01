def _check(mfu):
    if not 0 < mfu <= 1:
        raise ValueError("mfu must be in (0, 1]")


def gpu_hours(flops, peak, mfu):
    _check(mfu)
    return flops / (peak * mfu) / 3600


def days(flops, gpus, peak, mfu):
    return gpu_hours(flops, peak, mfu) / gpus / 24


def implied_mfu(params, tokens, gpus, days_used, peak):
    return 6 * params * tokens / (gpus * days_used * 86400 * peak)


def plausible(params, tokens, gpus, days_used, peak, low=0.2, high=0.7):
    return low <= implied_mfu(params, tokens, gpus, days_used, peak) <= high


def cost(flops, peak, mfu, price_per_gpu_hour):
    return gpu_hours(flops, peak, mfu) * price_per_gpu_hour

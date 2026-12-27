import math


def api_cost_per_request(input_tokens, output_tokens, input_price, output_price):
    return round((input_tokens * input_price + output_tokens * output_price) / 1e6, 8)


def self_hosted_monthly(gpus, hourly, hours=730):
    return round(gpus * hourly * hours, 2)


def gpus_needed(peak_rps, requests_per_gpu_second, headroom=1.3):
    return max(1, math.ceil(peak_rps * headroom / requests_per_gpu_second - 1e-9))


def break_even_requests(monthly_fixed, cost_per_request):
    return math.ceil(monthly_fixed / cost_per_request - 1e-9)


def compare(monthly_requests, peak_rps, requests_per_gpu_second, hourly, input_tokens, output_tokens,
            input_price, output_price, headroom=1.3):
    gpus = gpus_needed(peak_rps, requests_per_gpu_second, headroom)
    api = round(monthly_requests * api_cost_per_request(input_tokens, output_tokens, input_price, output_price), 2)
    own = self_hosted_monthly(gpus, hourly)
    util = round(monthly_requests / (gpus * requests_per_gpu_second * 3600 * 730), 3)
    return {"api": api, "self_hosted": own, "cheaper": "api" if api <= own else "self_hosted",
            "gpus": gpus, "utilization": util}

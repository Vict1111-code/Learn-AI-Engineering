def api_cost_per_request(input_tokens, output_tokens, input_price, output_price):
    raise NotImplementedError


def self_hosted_monthly(gpus, hourly, hours=730):
    raise NotImplementedError


def gpus_needed(peak_rps, requests_per_gpu_second, headroom=1.3):
    raise NotImplementedError


def break_even_requests(monthly_fixed, cost_per_request):
    raise NotImplementedError


def compare(monthly_requests, peak_rps, requests_per_gpu_second, hourly, input_tokens, output_tokens,
            input_price, output_price, headroom=1.3):
    raise NotImplementedError

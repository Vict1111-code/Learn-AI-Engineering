# E04. API or your own GPUs? The break-even point

**Scenario.** Finance asks whether running your own open-weight model would be cheaper than paying a hosted API per token. The honest answer is "it depends on how busy the GPUs would be". An API charges per token, so cost grows with traffic; your own GPUs cost the same per hour whether busy or idle. You write the comparison.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`.

- `api_cost_per_request(input_tokens, output_tokens, input_price, output_price)`: prices are dollars per million tokens. Round to 8 places.
- `self_hosted_monthly(gpus, hourly, hours=730)`: the fixed monthly cost of keeping `gpus` GPUs running, rounded to 2 places.
- `gpus_needed(peak_rps, requests_per_gpu_second, headroom=1.3)`: the whole number of GPUs to carry `peak_rps * headroom`, at least 1.
- `break_even_requests(monthly_fixed, cost_per_request)`: how many requests a month make the API cost as much as the fixed cost; round up to a whole number.
- `compare(monthly_requests, peak_rps, requests_per_gpu_second, hourly, input_tokens, output_tokens, input_price, output_price, headroom=1.3)`: return `{"api": ..., "self_hosted": ..., "cheaper": "api" or "self_hosted", "gpus": n, "utilization": ...}`. Costs are monthly dollars rounded to 2 places; `cheaper` is `"api"` on a tie; `utilization` is the average share of GPU capacity used, `monthly_requests / (gpus * requests_per_gpu_second * 3600 * 730)`, rounded to 3 places.

**What if** your traffic is mostly in office hours, with nights and weekends nearly idle? Your GPUs, sized for the peak, sit mostly unused, and the API looks better than the average traffic suggests. Autoscaling, or a cheaper model at night, changes the sum; so does putting other work, like batch jobs, on the idle hours.

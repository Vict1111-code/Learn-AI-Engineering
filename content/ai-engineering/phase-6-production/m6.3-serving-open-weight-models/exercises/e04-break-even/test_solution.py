from solution import api_cost_per_request, break_even_requests, compare, gpus_needed, self_hosted_monthly


def test_parts():
    assert api_cost_per_request(1200, 250, 0.60, 2.40) == 0.00132
    assert self_hosted_monthly(3, 2.50) == 5475.0
    assert gpus_needed(12, 5.4) == 3
    assert gpus_needed(0.1, 5.4) == 1
    assert gpus_needed(10, 6.5) == 2          # exactly 13 / 6.5 = 2
    assert break_even_requests(5475.0, 0.00132) == 4147728


def test_busy_service_self_hosts():
    r = compare(10_512_000, 12, 5.4, 2.50, 1200, 250, 0.60, 2.40)
    assert r == {"api": 13875.84, "self_hosted": 5475.0, "cheaper": "self_hosted", "gpus": 3, "utilization": 0.247}


def test_quiet_service_uses_the_api():
    r = compare(1_000_000, 3, 5.4, 2.50, 1200, 250, 0.60, 2.40)
    assert r["cheaper"] == "api" and r["api"] == 1320.0 and r["gpus"] == 1 and r["self_hosted"] == 1825.0

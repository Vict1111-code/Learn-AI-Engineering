import pytest
from solution import Ledger, cost, normalize_usage

# Example prices in dollars per million tokens. They are made up: look up your provider's current prices.
PRICES = {"input": 2.0, "cache_read": 0.2, "cache_write": 2.5, "output": 8.0}

RESP = {"input_tokens": 2006, "input_tokens_details": {"cached_tokens": 1920}, "output_tokens": 300,
        "output_tokens_details": {"reasoning_tokens": 0}, "total_tokens": 2306}
CHAT = {"prompt_tokens": 2006, "prompt_tokens_details": {"cached_tokens": 1920}, "completion_tokens": 300, "total_tokens": 2306}
ANTH = {"input_tokens": 21, "cache_read_input_tokens": 188086, "cache_creation_input_tokens": 0, "output_tokens": 393}


def test_openai_counts_cached_tokens_inside_the_input():
    want = {"input": 86, "cache_read": 1920, "cache_write": 0, "output": 300}
    assert normalize_usage("openai_responses", RESP) == want
    assert normalize_usage("openai_chat", CHAT) == want


def test_anthropic_counts_them_beside_it():
    assert normalize_usage("anthropic", ANTH) == {"input": 21, "cache_read": 188086, "cache_write": 0, "output": 393}
    first = {"input_tokens": 21, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 188086, "output_tokens": 393}
    assert normalize_usage("anthropic", first)["cache_write"] == 188086


def test_missing_details():
    assert normalize_usage("openai_responses", {"input_tokens": 10, "output_tokens": 5}) == {"input": 10, "cache_read": 0, "cache_write": 0, "output": 5}
    assert normalize_usage("openai_chat", {"prompt_tokens": 7, "prompt_tokens_details": None, "completion_tokens": 1})["input"] == 7
    assert normalize_usage("anthropic", {"input_tokens": 3, "cache_read_input_tokens": None, "output_tokens": 2})["cache_read"] == 0
    with pytest.raises(ValueError):
        normalize_usage("someone_else", {})


def test_cost():
    u = {"input": 1_000_000, "cache_read": 1_000_000, "cache_write": 1_000_000, "output": 1_000_000}
    assert cost(u, PRICES) == pytest.approx(2.0 + 0.2 + 2.5 + 8.0)
    assert cost(u, {"input": 1.0, "output": 4.0}) == pytest.approx(1 + 1 + 1 + 4)
    assert cost(normalize_usage("openai_chat", CHAT), PRICES) == pytest.approx((86 * 2 + 1920 * 0.2 + 300 * 8) / 1e6)


def test_ledger():
    led = Ledger()
    led.add("v1", "openai_chat", CHAT)
    led.add("v1", "anthropic", ANTH)
    led.add("v2", "openai_responses", {"input_tokens": 1000, "output_tokens": 100})
    assert led.totals() == {"input": 86 + 21 + 1000, "cache_read": 1920 + 188086, "cache_write": 0, "output": 300 + 393 + 100}
    assert led.cache_hit_rate() == pytest.approx(190006 / (1107 + 190006))
    rep = led.by_label(PRICES)
    assert rep["v1"]["calls"] == 2 and rep["v2"] == {"calls": 1, "tokens": 1100, "cost": pytest.approx((1000 * 2 + 100 * 8) / 1e6)}
    assert rep["v1"]["tokens"] == 86 + 1920 + 300 + 21 + 188086 + 393


def test_empty_ledger():
    assert Ledger().cache_hit_rate() == 0.0 and Ledger().by_label(PRICES) == {}

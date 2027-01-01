import random

from solution import RetryBudget, backoff, call, jittered


def test_backoff_doubles_up_to_the_cap():
    assert [backoff(a) for a in range(4)] == [0.1, 0.2, 0.4, 0.8]
    assert backoff(10) == 5.0
    assert backoff(2, base=1.0, cap=3.0) == 3.0


def test_jitter_stays_inside_the_backoff():
    rng = random.Random(42)
    waits = [jittered(3, rng) for _ in range(200)]
    assert all(0 <= w <= 0.8 for w in waits)
    assert len(set(waits)) > 150
    assert jittered(0, random.Random(1)) == jittered(0, random.Random(1))


def test_budget_refills_slowly_and_caps():
    b = RetryBudget(ratio=0.25, max_tokens=2.0, start=1.0)
    assert b.try_spend() and not b.try_spend()
    for _ in range(3):
        b.on_request()
    assert not b.try_spend()
    b.on_request()
    assert b.try_spend()
    for _ in range(100):
        b.on_request()
    assert b.tokens == 2.0


def test_call_retries_until_ok_and_sleeps_with_jitter():
    results = iter(["timeout", "overloaded", "ok"])
    slept = []
    status = call(lambda: next(results), RetryBudget(), slept.append, random.Random(3))
    assert status == ("ok", 3)
    assert len(slept) == 2 and 0 <= slept[0] <= 0.1 and 0 <= slept[1] <= 0.2


def test_call_does_not_retry_a_bad_request():
    slept = []
    assert call(lambda: "bad_request", RetryBudget(), slept.append, random.Random(0)) == ("bad_request", 1)
    assert slept == []


def test_the_budget_stops_a_retry_storm():
    calls = []

    def down():
        calls.append(1)
        return "overloaded"

    budget, rng = RetryBudget(), random.Random(7)
    results = [call(down, budget, lambda s: None, rng) for _ in range(1000)]
    assert all(status == "overloaded" for status, _ in results)
    assert len(calls) <= 1000 * 1.1 + 11
    assert len(calls) > 1000

from solution import answer, attempt, timeouts


def takes(seconds, status="ok"):
    return lambda timeout: (status, seconds)


def test_timeouts_plan_for_the_worst_case():
    chain = [("retrieval", 0.5), ("primary", 4.0), ("fallback", 3.0)]
    assert timeouts(8.0, chain) == [("retrieval", 0.5), ("primary", 4.0), ("fallback", 3.0)]
    assert timeouts(6.0, chain) == [("retrieval", 0.5), ("primary", 4.0), ("fallback", 1.4)]
    assert timeouts(4.5, chain) == [("retrieval", 0.5), ("primary", 3.9)]
    total = sum(t for _, t in timeouts(6.0, chain))
    assert total <= 6.0


def test_attempt_stops_waiting_at_the_timeout():
    assert attempt(takes(1.2), 4.0) == ("ok", 1.2)
    assert attempt(takes(30.0), 4.0) == ("timeout", 4.0)
    assert attempt(takes(0.05, "error"), 4.0) == ("error", 0.05)


def test_healthy_primary_answers():
    r = answer(8.0, [("primary", 4.0, takes(1.5)), ("fallback", 3.0, takes(1.0))])
    assert r == {"by": "primary", "elapsed": 1.5, "tried": [("primary", "ok")]}


def test_slow_primary_times_out_and_fallback_answers_in_time():
    r = answer(8.0, [("primary", 4.0, takes(30.0)), ("fallback", 3.0, takes(2.0))])
    assert r == {"by": "fallback", "elapsed": 6.0, "tried": [("primary", "timeout"), ("fallback", "ok")]}


def test_a_fast_error_leaves_time_for_the_fallback():
    seen = []

    def fallback(timeout):
        seen.append(timeout)
        return "ok", 3.5

    r = answer(8.0, [("primary", 4.0, takes(0.2, "error")), ("fallback", 5.0, fallback)])
    assert r["by"] == "fallback" and seen == [5.0]
    assert r["elapsed"] == 3.7


def test_no_time_left_is_an_honest_failure():
    calls = []

    def never(timeout):
        calls.append(timeout)
        return "ok", 0.1

    r = answer(4.0, [("primary", 4.0, takes(30.0)), ("fallback", 3.0, never)])
    assert r == {"by": None, "elapsed": 3.9, "tried": [("primary", "timeout")]}
    assert calls == []

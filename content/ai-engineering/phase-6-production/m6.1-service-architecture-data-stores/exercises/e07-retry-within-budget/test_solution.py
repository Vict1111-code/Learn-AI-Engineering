from solution import backoff, call_with_retries


class Clock:
    def __init__(self):
        self.now = 0.0
        self.sleeps = []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(round(seconds, 3))
        self.now += seconds


def provider(script, clock, seen):
    """A fake model API: each call takes `took` seconds (or the timeout, if shorter) and answers."""
    answers = iter(script)

    def call(timeout):
        seen.append(round(timeout, 3))
        took, status, body = next(answers)
        clock.now += min(took, timeout)
        return (504, {"error": "timeout"}) if took > timeout else (status, body)
    return call


def run(script, **kw):
    clock, seen = Clock(), []
    args = dict(max_retries=3, attempt_timeout=6.0, budget=30.0, rand=lambda: 1.0)
    args.update(kw)
    out = call_with_retries(provider(script, clock, seen), clock=clock, sleep=clock.sleep, **args)
    return out, clock, seen


def test_backoff_doubles_and_stops_at_the_cap():
    assert [backoff(n) for n in range(1, 7)] == [0.5, 1.0, 2.0, 4.0, 8.0, 8.0]
    assert backoff(3, base=1.0, cap=3.0) == 3.0


def test_success_after_passing_failures():
    out, clock, _ = run([(1, 503, {}), (1, 500, {}), (1, 200, {"reply": "ok"})])
    assert out == {"status": 200, "body": {"reply": "ok"}, "attempts": 3}
    assert clock.sleeps == [0.5, 1.0]


def test_permanent_errors_are_not_retried():
    for status in (400, 401, 403, 422):
        out, clock, _ = run([(1, status, {"error": "no"}), (1, 200, {})])
        assert out["attempts"] == 1 and out["status"] == status and clock.sleeps == []


def test_gives_up_after_max_retries():
    out, clock, _ = run([(1, 503, {})] * 10, max_retries=2)
    assert out["attempts"] == 3 and out["status"] == 503
    assert clock.sleeps == [0.5, 1.0]


def test_jitter_scales_the_wait():
    _, clock, _ = run([(1, 503, {}), (1, 503, {}), (1, 200, {})], rand=lambda: 0.25)
    assert clock.sleeps == [0.125, 0.25]


def test_retry_after_is_respected():
    _, clock, _ = run([(1, 429, {"retry_after": 3}), (1, 200, {})])
    assert clock.sleeps == [3.0]


def test_the_last_try_gets_only_the_time_that_is_left():
    # each try hangs for 10 s and is cut at 6 s; after waits of 0.5 and 1, only 5.5 s are left
    out, clock, seen = run([(10, 200, {})] * 10, budget=19.0)
    assert seen == [6.0, 6.0, 5.5]
    assert out["status"] == 504 and out["attempts"] == 3
    assert clock.now == 19.0


def test_no_sleep_that_would_pass_the_deadline():
    out, clock, _ = run([(5, 503, {}), (5, 503, {})], budget=10.0, base=8.0)
    assert out["attempts"] == 1 and clock.sleeps == [] and clock.now == 5

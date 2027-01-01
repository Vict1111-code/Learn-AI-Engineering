from solution import bad_rate, first_bad_hour, split_by, suspects


def ev(hour, route, prompt, model, bad):
    return {"hour": hour, "attrs": {"route": route, "prompt_version": prompt, "model": model}, "bad": bad}


BASELINE = ([ev("09", "delivery", "v6", "m1", i % 20 == 0) for i in range(60)]
            + [ev("09", "refund", "v6", "m1", i % 20 == 0) for i in range(40)])
INCIDENT = ([ev("10", "delivery", "v6", "m1", i % 20 == 0) for i in range(30)]
            + [ev("10", "refund", "v6", "m1", i % 10 == 0) for i in range(10)]
            + [ev("11", "delivery", "v6", "m1", i % 20 == 0) for i in range(30)]
            + [ev("11", "refund", "v7", "m1", i % 2 == 0) for i in range(30)]
            + [ev("11", "refund", "v7", "m2", True) for _ in range(3)])


def test_bad_rate():
    assert bad_rate(BASELINE) == 0.05
    assert bad_rate([]) == 0.0


def test_split_by():
    s = split_by(INCIDENT, "prompt_version")
    assert s == {"v6": (5, 70), "v7": (18, 33)}


def test_suspects_rank_by_lift():
    rows = suspects(BASELINE, INCIDENT, ["route", "prompt_version", "model"])
    assert rows[0] == ("prompt_version", "v7", 0.0, 0.5455, 0.5455)
    assert rows[1] == ("route", "refund", 0.05, 0.4419, 0.3919)
    assert ("model", "m2", 0.0, 1.0, 1.0) not in rows


def test_suspects_min_count():
    rows = suspects(BASELINE, INCIDENT, ["model"], min_count=3)
    assert rows[0] == ("model", "m2", 0.0, 1.0, 1.0)


def test_first_bad_hour():
    assert first_bad_hour(INCIDENT, "route", "refund", 0.3) == "11"
    assert first_bad_hour(INCIDENT, "route", "refund", 0.1) == "10"
    assert first_bad_hour(INCIDENT, "route", "delivery", 0.3) is None
    assert first_bad_hour(INCIDENT, "model", "m2", 0.5, min_count=5) is None

from solution import sprayers


def test_spray_is_many_users_one_source():
    fails = [("a.b.c.d", u) for u in ["ada", "bola", "chidi", "deng", "eze"]]
    assert sprayers(fails) == ["a.b.c.d"]


def test_brute_force_is_not_a_spray():
    # one account, many attempts: must NOT be flagged as a spray
    fails = [("a.b.c.d", "ada")] * 20
    assert sprayers(fails) == []


def test_threshold():
    fails = [("x", "u1"), ("x", "u2"), ("x", "u3")]
    assert sprayers(fails, min_users=3) == ["x"]
    assert sprayers(fails, min_users=4) == []


def test_two_sources():
    fails = [("x", f"u{i}") for i in range(5)] + [("y", "same"), ("y", "same")]
    assert sprayers(fails) == ["x"]

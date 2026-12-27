from solution import bucket, is_on, share_on, variant

USERS = [f"user-{i}" for i in range(2000)]


def test_bucket_is_stable_and_spread():
    assert bucket("prompt-v8", "ada") == bucket("prompt-v8", "ada")
    assert 0 <= bucket("prompt-v8", "ada") < 100
    counts = [0] * 10
    for u in USERS:
        counts[bucket("prompt-v8", u) // 10] += 1
    assert min(counts) > 150 and max(counts) < 250
    assert sum(bucket("a", u) == bucket("b", u) for u in USERS) < 60


def test_is_on_order():
    flag = {"name": "prompt-v8", "enabled": True, "percent": 0, "allow_tenants": ["kora-beta"], "deny_tenants": ["lumen"]}
    assert is_on(flag, "kora-beta", "ada")
    assert not is_on(flag, "kora", "ada")
    flag["percent"] = 100
    assert is_on(flag, "kora", "ada")
    assert not is_on(flag, "lumen", "ada")
    flag["enabled"] = False
    assert not is_on(flag, "kora-beta", "ada")
    assert not is_on({"name": "x"}, "kora", "ada")


def test_percentages_grow_monotonically():
    flag = {"name": "prompt-v8", "enabled": True, "percent": 5}
    on5 = {u for u in USERS if is_on(flag, "kora", u)}
    flag["percent"] = 25
    on25 = {u for u in USERS if is_on(flag, "kora", u)}
    assert on5 <= on25                        # nobody who had the new prompt loses it
    assert 0.03 < len(on5) / len(USERS) < 0.07 and 0.22 < len(on25) / len(USERS) < 0.28
    assert share_on(flag, "kora", USERS) == round(len(on25) / len(USERS), 3)
    assert share_on(flag, "kora", []) == 0.0


def test_variant():
    v9 = {"name": "prompt-v9", "enabled": True, "allow_tenants": ["kora-beta"]}
    v8 = {"name": "prompt-v8", "enabled": True, "percent": 100}
    assert variant([(v9, "v9"), (v8, "v8")], "kora-beta", "ada", "v7") == "v9"
    assert variant([(v9, "v9"), (v8, "v8")], "kora", "ada", "v7") == "v8"
    v8["enabled"] = False
    assert variant([(v9, "v9"), (v8, "v8")], "kora", "ada", "v7") == "v7"

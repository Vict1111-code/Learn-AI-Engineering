from solution import DEFAULTS, comparable, differences, effective, ignored

# Shaped like the generation_config.json files of the two models of Example 3 (a few fields only).
SMOL = {"bos_token_id": 1, "eos_token_id": 2}
QWEN = {"do_sample": True, "temperature": 0.7, "top_k": 20, "top_p": 0.8, "repetition_penalty": 1.1}


def test_no_settings_means_different_things():
    a, b = effective(SMOL, {}), effective(QWEN, {})
    assert a["do_sample"] is False and b["do_sample"] is True
    assert a["eos_token_id"] == 2 and b["top_k"] == 20


def test_the_call_wins():
    got = effective(QWEN, {"do_sample": False, "max_new_tokens": 64})
    assert got["do_sample"] is False and got["max_new_tokens"] == 64 and got["repetition_penalty"] == 1.1


def test_inputs_are_not_changed():
    config, call = dict(QWEN), {"top_p": 0.9}
    effective(config, call)
    assert config == QWEN and call == {"top_p": 0.9} and DEFAULTS["top_p"] == 1.0


def test_ignored_settings():
    assert ignored(effective(SMOL, {"temperature": 0.2})) == ["temperature"]
    assert ignored(effective(QWEN, {"do_sample": False})) == ["temperature", "top_k", "top_p"]
    assert ignored(effective(QWEN, {})) == []


def test_differences():
    a = effective(SMOL, {"do_sample": False, "max_new_tokens": 64}) | {"model": "A"}
    b = effective(QWEN, {"do_sample": False, "max_new_tokens": 64}) | {"model": "B"}
    assert differences(a, b) == ["bos_token_id", "eos_token_id", "repetition_penalty", "temperature", "top_k", "top_p"]
    assert differences({"model": "A", "x": 1}, {"model": "B", "x": 1}) == []


def test_comparable():
    pinned = {"do_sample": False, "max_new_tokens": 64, "repetition_penalty": 1.0}
    a = effective(SMOL, pinned) | {"model": "A"}
    b = effective(SMOL, pinned) | {"model": "B"}
    assert comparable(a, b)
    sa = a | {"do_sample": True, "seed": None}
    sb = b | {"do_sample": True, "seed": None}
    assert not comparable(sa, sb), "sampling without a seed cannot be repeated"
    assert comparable(sa | {"seed": 0}, sb | {"seed": 0})
    assert not comparable(a, b | {"max_new_tokens": 65})

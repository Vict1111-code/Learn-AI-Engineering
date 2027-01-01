import copy

from solution import find_secrets, is_secret_key, looks_like_secret, redact

CONFIG = {
    "partner": "Swift Couriers",
    "environments": [
        {"name": "test", "url": "https://test.example", "auth": {"user": "kora", "password": "hunter2"}},
        {"name": "live", "url": "https://live.example", "API-Key": {"id": 7, "value": "abc"},
         "notes": "sk-live-4f9a8b7c6d5e4f3a2b1c"},
    ],
    "retries": 3,
    "token_expires_in": 3600,
}


def test_key_rule():
    assert is_secret_key("password") and is_secret_key("Password") and is_secret_key("API-Key")
    assert is_secret_key("access-token") and not is_secret_key("token_expires_in") and not is_secret_key("user")


def test_prefix_rule():
    assert looks_like_secret("sk-live-4f9a8b7c6d5e4f3a2b1c")
    assert looks_like_secret("AKIA" + "X" * 16)
    assert not looks_like_secret("sk-short") and not looks_like_secret("ask-me-anything-please-now")
    assert not looks_like_secret(12345678901234567890)


def test_paths_depth_first():
    assert find_secrets(CONFIG) == [
        "$.environments[0].auth.password",
        "$.environments[1].API-Key",
        "$.environments[1].notes",
    ]


def test_redact_replaces_and_does_not_change_the_input():
    before = copy.deepcopy(CONFIG)
    clean = redact(CONFIG)
    assert CONFIG == before
    assert clean["environments"][0]["auth"] == {"user": "kora", "password": "[REDACTED]"}
    assert clean["environments"][1]["API-Key"] == "[REDACTED]"            # a whole dict, not looked inside
    assert clean["environments"][1]["notes"] == "[REDACTED]"
    assert clean["retries"] == 3 and clean["token_expires_in"] == 3600 and clean["partner"] == "Swift Couriers"


def test_lists_and_top_level_values():
    data = [{"token": None}, ["ghp_" + "a" * 20, "fine"], 4]
    assert find_secrets(data) == ["$[0].token", "$[1][0]"]
    assert redact(data) == [{"token": "[REDACTED]"}, ["[REDACTED]", "fine"], 4]
    assert find_secrets("xoxb-" + "1" * 20) == ["$"] and redact("xoxb-" + "1" * 20) == "[REDACTED]"


def test_nothing_to_find():
    assert find_secrets({"a": [1, 2, {"b": "c"}]}) == [] and redact({"a": [1, {"b": "c"}]}) == {"a": [1, {"b": "c"}]}
    assert find_secrets([]) == [] and redact(None) is None

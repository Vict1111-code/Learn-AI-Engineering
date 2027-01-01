import json

from solution import find_secrets, is_reference, looks_like_key, mask, scan_text, secret_name

KEY = "sk-" + "a1B2c3D4e5F6g7H8i9J0k1L2"

CONFIG = {
    "model": "large-2026-11-04",
    "timeout_s": 8,
    "database": {"host": "db.internal", "password": "hunter2-lagos"},
    "providers": [
        {"name": "primary", "api_key": "${OPENAI_API_KEY}"},
        {"name": "fallback", "api_key": "secret://kora/fallback"},
        {"name": "debug", "notes": KEY},
    ],
    "tokens_per_minute": 90000,
    "admin": {"passwords": ["first-pass", "", "${ADMIN_PASSWORD}"]},
}


def test_names_and_shapes():
    assert secret_name("DB_PASSWORD") and secret_name("apiKey") and secret_name("client_secret")
    assert not secret_name("host") and not secret_name("timeout_s")
    assert looks_like_key(KEY)
    assert not looks_like_key("sk-short")
    assert looks_like_key("AKIA" + "ABCDEFGHIJ123456") and not looks_like_key("AKIA" + "abcdefghij123456")
    assert looks_like_key("ghp_" + "x" * 36) and not looks_like_key("ghp_" + "x" * 35)


def test_references():
    assert is_reference("${OPENAI_API_KEY}") and is_reference("secret://kora/openai")
    assert not is_reference("$OPENAI_API_KEY") and not is_reference("hunter2")


def test_find_secrets_in_nested_config():
    assert find_secrets(CONFIG) == [
        ("admin.passwords[0]", "secret-named key"),
        ("database.password", "secret-named key"),
        ("providers[2].notes", "looks like a key"),
    ]


def test_numbers_and_clean_files():
    assert find_secrets({"tokens_per_minute": 90000, "retry_token_budget": 0.1, "secret_rotation_days": None}) == []
    assert find_secrets({}) == []
    assert find_secrets({"list": [[KEY]]}) == [("list[0][0]", "looks like a key")]


def test_mask_never_shows_the_whole_value():
    assert mask(KEY) == "sk-a****"
    assert mask("hunter2") == "****"
    assert KEY not in mask(KEY)


def test_scan_text_tells_unreadable_from_clean():
    assert scan_text(json.dumps(CONFIG))[1] == ("database.password", "secret-named key")
    assert scan_text('{"model": "small"}') == []
    assert scan_text("") is None
    assert scan_text("{not json") is None
    assert scan_text("[1, 2]") is None

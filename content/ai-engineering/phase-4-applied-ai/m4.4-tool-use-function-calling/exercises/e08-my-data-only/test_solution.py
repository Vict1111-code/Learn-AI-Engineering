import base64
import hashlib
import hmac
import json

import pytest
from solution import make_token, my_results, read_token

SECRET = b"server-side-secret-for-tests-only"
DB = [
    {"user": "amina", "project": "go-reloaded", "grade": 1.2, "date": "2026-11-02"},
    {"user": "amina", "project": "ascii-art", "grade": 0.9, "date": "2026-11-20"},
    {"user": "kofi", "project": "go-reloaded", "grade": 1.0, "date": "2026-11-03"},
    {"user": "kofi", "project": "ascii-art", "grade": 1.1, "date": "2026-11-21"},
    {"user": "kofi", "project": "ascii-art-web", "grade": 1.3, "date": "2026-11-21"},
    {"user": "kofi", "project": "groupie-tracker", "grade": 0.8, "date": "2026-12-01"},
]


def test_token_format():
    tok = make_token("kofi", SECRET, 1000)
    part, sig = tok.split(".")
    assert "=" not in tok
    assert json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))) == {"exp": 1000, "sub": "kofi"}
    want = base64.urlsafe_b64encode(hmac.new(SECRET, part.encode(), hashlib.sha256).digest()).decode().rstrip("=")
    assert sig == want


def test_read_token():
    tok = make_token("kofi", SECRET, 1000)
    assert read_token(tok, SECRET, 999) == "kofi"
    with pytest.raises(PermissionError, match="expired"):
        read_token(tok, SECRET, 1000)
    with pytest.raises(PermissionError, match="bad token"):
        read_token(tok, b"another-secret", 0)
    forged_part = base64.urlsafe_b64encode(json.dumps({"exp": 1000, "sub": "amina"}, sort_keys=True).encode()).decode().rstrip("=")
    with pytest.raises(PermissionError, match="bad token"):
        read_token(forged_part + "." + tok.split(".")[1], SECRET, 0)
    for junk in ("", "a.b.c", "nodot"):
        with pytest.raises(PermissionError, match="bad token"):
            read_token(junk, SECRET, 0)


def test_only_the_signed_in_learner():
    out = my_results(make_token("kofi", SECRET, 1000), {}, DB, SECRET, 10)
    assert out["ok"] and out["total"] == 4
    assert out["results"] == [
        {"project": "groupie-tracker", "grade": 0.8, "date": "2026-12-01"},
        {"project": "ascii-art", "grade": 1.1, "date": "2026-11-21"},
        {"project": "ascii-art-web", "grade": 1.3, "date": "2026-11-21"},
        {"project": "go-reloaded", "grade": 1.0, "date": "2026-11-03"},
    ]


def test_filters_and_limits():
    tok = make_token("kofi", SECRET, 1000)
    out = my_results(tok, {"project": "ASCII", "limit": 1}, DB, SECRET, 10)
    assert out == {"ok": True, "total": 2, "results": [{"project": "ascii-art", "grade": 1.1, "date": "2026-11-21"}]}
    for bad in (0, 21, "5", True):
        assert my_results(tok, {"limit": bad}, DB, SECRET, 10) == {"ok": False, "error": "limit must be 1 to 20"}


def test_the_model_cannot_choose_the_user():
    tok = make_token("kofi", SECRET, 1000)
    for key in ("user_id", "user"):
        out = my_results(tok, {key: "amina"}, DB, SECRET, 10)
        assert out["ok"] is False and out["error"].startswith("user_id is not an argument")


def test_bad_or_old_tokens_say_only_sign_in_again():
    assert my_results(make_token("kofi", SECRET, 5), {}, DB, SECRET, 10) == {"ok": False, "error": "sign in again"}
    assert my_results("garbage", {}, DB, SECRET, 10) == {"ok": False, "error": "sign in again"}
    assert my_results(make_token("nobody", SECRET, 1000), {}, DB, SECRET, 10) == {"ok": True, "total": 0, "results": []}

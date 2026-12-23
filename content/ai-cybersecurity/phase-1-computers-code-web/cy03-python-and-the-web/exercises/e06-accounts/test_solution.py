import sqlite3

import pytest
import solution
import werkzeug.security
from solution import password_ok, sign_up

GOOD = "four tired goats sing"
NAME = "Choose a name of 3 to 20 small letters and digits."
SHORT = "Use at least 15 characters. A short sentence is easy to remember."


@pytest.fixture
def db():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE users (name TEXT PRIMARY KEY, password_hash TEXT NOT NULL)")
    return c


def stored(db, name):
    return db.execute("SELECT password_hash FROM users WHERE name = ?", (name,)).fetchone()[0]


def test_sign_up_and_log_in(db):
    assert sign_up(db, "ngozi", GOOD) is None
    assert password_ok(db, "ngozi", GOOD) is True
    assert password_ok(db, "ngozi", GOOD + " ") is False
    assert password_ok(db, "ngozi", "") is False


def test_only_a_slow_salted_hash_is_stored(db):
    sign_up(db, "ngozi", GOOD)
    sign_up(db, "chuka", GOOD)
    a, b = stored(db, "ngozi"), stored(db, "chuka")
    assert GOOD not in a and a.startswith(("scrypt:", "pbkdf2:")), "use generate_password_hash"
    assert a != b, "two people with the same password must not have the same hash"


@pytest.mark.parametrize("name", ["", "ab", "a" * 21, "Ngozi", "ngozi ", "ngo zi", "ngozi'", "<b>x</b>", "ngözi", "١٢٣"])
def test_bad_names(db, name):
    assert sign_up(db, name, GOOD) == NAME


def test_name_edges(db):
    assert sign_up(db, "abc", GOOD) is None and sign_up(db, "a" * 19 + "1", GOOD) is None


def test_password_edge(db):
    assert sign_up(db, "ngozi", "a" * 14) == SHORT
    assert sign_up(db, "ngozi", "a" * 15) is None


def test_first_problem_wins(db):
    assert sign_up(db, "x", "short") == NAME


def test_a_taken_name_keeps_its_password(db):
    sign_up(db, "ngozi", GOOD)
    assert sign_up(db, "ngozi", "another long password") == "That name is taken."
    assert password_ok(db, "ngozi", GOOD) is True and password_ok(db, "ngozi", "another long password") is False


def test_unknown_names(db):
    sign_up(db, "ngozi", GOOD)
    assert password_ok(db, "nobody", GOOD) is False
    assert password_ok(db, "nobody", "no account has this password") is False
    assert password_ok(db, "x' OR '1'='1", GOOD) is False


def test_unknown_names_take_as_long(db, monkeypatch):
    sign_up(db, "ngozi", GOOD)
    calls = []
    real = werkzeug.security.check_password_hash
    for module in (solution, werkzeug.security):
        if hasattr(module, "check_password_hash"):
            monkeypatch.setattr(module, "check_password_hash", lambda *a: calls.append(1) or real(*a))
    password_ok(db, "nobody", GOOD)
    assert calls, "for an unknown name, check a hash as well. Otherwise the fast answer gives it away"

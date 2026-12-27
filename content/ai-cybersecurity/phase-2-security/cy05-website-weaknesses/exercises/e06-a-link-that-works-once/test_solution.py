import hashlib
import sqlite3

import pytest
from solution import finish, start
from werkzeug.security import check_password_hash

NOW = 1_800_000_000
NEW = "every monday it rains"


@pytest.fixture
def path(tmp_path):
    p = str(tmp_path / "t.db")
    c = sqlite3.connect(p)
    c.execute("CREATE TABLE users (name TEXT PRIMARY KEY, password_hash TEXT NOT NULL, version INTEGER NOT NULL)")
    c.execute("CREATE TABLE resets (name TEXT PRIMARY KEY, token_hash TEXT NOT NULL, ends INTEGER NOT NULL)")
    c.executemany("INSERT INTO users VALUES (?, 'old', 3)", [("ngozi",), ("bello",)])
    c.commit()
    c.close()
    return p


@pytest.fixture
def db(path):
    c = sqlite3.connect(path)
    yield c
    c.close()


def user(db, name="ngozi"):
    return db.execute("SELECT password_hash, version FROM users WHERE name = ?", (name,)).fetchone()


def test_the_normal_way(db):
    token = start(db, "ngozi", NOW)
    assert finish(db, token, NEW, NOW + 60) is True
    stored, version = user(db)
    assert check_password_hash(stored, NEW) and version == 4
    assert user(db, "bello") == ("old", 3)


def test_unknown_people(db):
    assert start(db, "nobody", NOW) is None
    assert db.execute("SELECT COUNT(*) FROM resets").fetchone() == (0,)


def test_the_token_is_random_and_long(db):
    tokens = {start(db, name, NOW) for name in ("ngozi", "bello") * 5}
    assert len(tokens) == 10 and all(len(t) >= 43 for t in tokens)


def test_the_token_is_not_in_the_database(db):
    token = start(db, "ngozi", NOW)
    row = db.execute("SELECT * FROM resets").fetchone()
    assert token not in str(row) and hashlib.sha256(token.encode()).hexdigest() in row


def test_it_works_once(db):
    token = start(db, "ngozi", NOW)
    assert finish(db, token, NEW, NOW) is True
    assert finish(db, token, "another long password", NOW) is False
    assert check_password_hash(user(db)[0], NEW) and user(db)[1] == 4


def test_thirty_minutes(db):
    assert finish(db, start(db, "ngozi", NOW), NEW, NOW + 1801) is False and user(db) == ("old", 3)
    assert finish(db, start(db, "ngozi", NOW), NEW, NOW + 1800) is True


def test_only_the_newest_link(db):
    first, second = start(db, "ngozi", NOW), start(db, "ngozi", NOW + 1)
    assert finish(db, first, NEW, NOW + 2) is False
    assert finish(db, second, NEW, NOW + 2) is True


def test_links_of_different_people(db):
    a, b = start(db, "ngozi", NOW), start(db, "bello", NOW)
    assert finish(db, a, NEW, NOW) is True and user(db, "bello") == ("old", 3)
    assert finish(db, b, "a completely different one", NOW) is True


def test_a_short_password_does_not_use_up_the_link(db):
    token = start(db, "ngozi", NOW)
    with pytest.raises(ValueError):
        finish(db, token, "a" * 14, NOW)
    assert user(db) == ("old", 3)
    assert finish(db, token, "a" * 15, NOW) is True


def test_a_short_password_with_a_bad_token_is_simply_false(db):
    assert finish(db, "nonsense", "short", NOW) is False


@pytest.mark.parametrize("token", ["", "x", "ngozi", "'", "%", "é✓", "\udcff", "0" * 5000, "old"])
def test_nonsense_never_crashes(db, token):
    start(db, "ngozi", NOW)
    assert finish(db, token, NEW, NOW) is False and user(db) == ("old", 3)


def test_the_stored_value_is_not_a_token(db):
    start(db, "ngozi", NOW)
    assert finish(db, db.execute("SELECT token_hash FROM resets").fetchone()[0], NEW, NOW) is False


def test_everything_is_saved(db, path):
    token = start(db, "ngozi", NOW)
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM resets").fetchone() == (1,)
    finish(db, token, NEW, NOW)
    assert user(other)[1] == 4
    other.close()

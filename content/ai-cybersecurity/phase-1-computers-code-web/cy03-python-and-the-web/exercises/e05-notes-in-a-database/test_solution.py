import sqlite3

import pytest
from solution import add_note, change_note, delete_note, get_note, list_notes


@pytest.fixture
def path(tmp_path):
    p = str(tmp_path / "notes.db")
    db = sqlite3.connect(p)
    db.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT NOT NULL, text TEXT NOT NULL)")
    db.commit()
    db.close()
    return p


@pytest.fixture
def db(path):
    c = sqlite3.connect(path)
    yield c
    c.close()


def everything(db):
    return db.execute("SELECT owner, text FROM notes ORDER BY id").fetchall()


def test_add_and_list_newest_first(db):
    a, b = add_note(db, "ngozi", "order gloves"), add_note(db, "ngozi", "call the lab")
    assert list_notes(db, "ngozi") == [(b, "call the lab"), (a, "order gloves")] and a != b


def test_get(db):
    n = add_note(db, "ngozi", "order gloves")
    assert get_note(db, "ngozi", n) == "order gloves"
    assert get_note(db, "ngozi", 999) is None


def test_change(db):
    n, other = add_note(db, "ngozi", "old"), add_note(db, "ngozi", "stays")
    assert change_note(db, "ngozi", n, "new") is True
    assert get_note(db, "ngozi", n) == "new" and get_note(db, "ngozi", other) == "stays"
    assert change_note(db, "ngozi", 999, "x") is False


def test_delete(db):
    n, other = add_note(db, "ngozi", "old"), add_note(db, "ngozi", "stays")
    assert delete_note(db, "ngozi", n) is True
    assert list_notes(db, "ngozi") == [(other, "stays")]
    assert delete_note(db, "ngozi", n) is False


def test_nobody_reaches_another_persons_note(db):
    n = add_note(db, "bello", "salaries")
    assert list_notes(db, "chuka") == [] and get_note(db, "chuka", n) is None
    assert change_note(db, "chuka", n, "hacked") is False and delete_note(db, "chuka", n) is False
    assert everything(db) == [("bello", "salaries")]


def test_everything_is_saved_for_other_connections(db, path):
    n, gone = add_note(db, "ngozi", "one"), add_note(db, "ngozi", "two")
    change_note(db, "ngozi", n, "changed")
    delete_note(db, "ngozi", gone)
    other = sqlite3.connect(path)
    assert everything(other) == [("ngozi", "changed")]
    other.close()


def test_normal_people_have_quotation_marks(db):
    n = add_note(db, "o'brien", "it's Ada's \"file\"; -- see below")
    assert get_note(db, "o'brien", n) == "it's Ada's \"file\"; -- see below"
    assert change_note(db, "o'brien", n, "that's all") is True


@pytest.mark.parametrize("bad", ["x' OR '1'='1", "x' OR 1=1 --", "'; DROP TABLE notes; --"])
def test_injection_finds_nothing_and_changes_nothing(db, bad):
    n = add_note(db, "bello", "salaries")
    assert list_notes(db, bad) == [] and get_note(db, bad, n) is None
    assert change_note(db, bad, n, "hacked") is False and delete_note(db, bad, n) is False
    assert everything(db) == [("bello", "salaries")]


def test_the_number_is_not_trusted_either(db):
    add_note(db, "bello", "salaries")
    add_note(db, "ngozi", "mine")
    assert get_note(db, "ngozi", "1 OR 1=1") is None and delete_note(db, "ngozi", "1 OR 1=1") is False
    assert len(everything(db)) == 2


def test_injection_in_the_text_is_only_text(db):
    n = add_note(db, "ngozi", "a")
    add_note(db, "bello", "b")
    change_note(db, "ngozi", n, "x' WHERE 1=1 --")
    assert everything(db) == [("ngozi", "x' WHERE 1=1 --"), ("bello", "b")]

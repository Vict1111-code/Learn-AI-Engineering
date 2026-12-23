import re

import pytest
from app import create_app

GOOD = "four tired goats sing"


@pytest.fixture
def app(tmp_path):
    return create_app(str(tmp_path / "test.db"))


def person(app, name):
    c = app.test_client()
    c.post("/signup", data={"name": name, "password": GOOD})
    c.post("/login", data={"name": name, "password": GOOD})
    return c


def numbers(c):
    return re.findall(r"/notes/(\d+)/edit", c.get("/").text)


def test_note_is_saved(app):
    a = person(app, "ngozi")
    a.post("/notes", data={"text": "order gloves"})
    assert "order gloves" in a.get("/").text


def test_empty_note(app):
    assert person(app, "ngozi").post("/notes", data={"text": " "}).status_code == 400


def test_short_password(app):
    assert app.test_client().post("/signup", data={"name": "ngozi", "password": "a" * 14}).status_code == 400


def test_wrong_password(app):
    person(app, "ngozi")
    assert app.test_client().post("/login", data={"name": "ngozi", "password": "x"}).status_code == 401


def test_stranger(app):
    assert app.test_client().get("/").headers["Location"] == "/login"


@pytest.mark.parametrize("what", ["edit", "delete"])
def test_b_cannot_touch_the_note_of_a(app, what):
    a, b = person(app, "ngozi"), person(app, "chuka")
    a.post("/notes", data={"text": "private"})
    n = numbers(a)[0]
    assert b.post(f"/notes/{n}/{what}", data={"text": "hacked"}).status_code == 404
    assert "private" in a.get("/").text


def test_b_cannot_read_the_note_of_a(app):
    a, b = person(app, "ngozi"), person(app, "chuka")
    a.post("/notes", data={"text": "private"})
    assert b.get(f"/notes/{numbers(a)[0]}/edit").status_code == 404


def test_delete_needs_post(app):
    a = person(app, "ngozi")
    a.post("/notes", data={"text": "x"})
    assert a.get(f"/notes/{numbers(a)[0]}/delete").status_code == 405


def test_script_is_text(app):
    a = person(app, "ngozi")
    a.post("/notes", data={"text": "<script>"})
    assert "<script>" not in a.get("/").text

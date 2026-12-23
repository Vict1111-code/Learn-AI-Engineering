import pytest
from solution import create_app


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def ngozi(app):
    c = app.test_client()
    c.get("/as/ngozi")
    return c


@pytest.fixture
def bello(app):
    c = app.test_client()
    c.get("/as/bello")
    return c


def test_everything_that_worked_still_works(ngozi):
    assert "Order gloves" in ngozi.get("/").text and "salaries" not in ngozi.get("/").text
    assert "Order gloves" in ngozi.get("/notes/2").text
    ngozi.post("/notes", data={"text": "Call the lab"})
    assert "Call the lab" in ngozi.get("/").text
    assert ngozi.post("/notes/2/edit", data={"text": "Order masks"}).status_code in (302, 303)
    assert "Order masks" in ngozi.get("/notes/2").text
    assert ngozi.post("/notes/2/delete").status_code in (302, 303)
    assert ngozi.get("/notes/2").status_code == 404


def test_reading(ngozi):
    r = ngozi.get("/notes/1")
    assert r.status_code == 404 and "salaries" not in r.text


def test_changing(ngozi, bello):
    assert ngozi.post("/notes/1/edit", data={"text": "hacked"}).status_code == 404
    assert "salaries" in bello.get("/notes/1").text


def test_deleting(ngozi, bello):
    assert ngozi.post("/notes/1/delete").status_code == 404
    assert "salaries" in bello.get("/notes/1").text


def test_somebody_elses_note_looks_like_no_note(ngozi):
    assert ngozi.get("/notes/1").text == ngozi.get("/notes/999").text
    assert ngozi.post("/notes/999/delete").status_code == 404


def test_an_unknown_note_is_not_a_crash(ngozi):
    ngozi.application.config["PROPAGATE_EXCEPTIONS"] = False
    assert ngozi.get("/notes/999").status_code == 404


def test_nobody_can_write_in_another_name(ngozi, bello):
    ngozi.post("/notes", data={"text": "I resign", "owner": "bello"})
    assert "I resign" not in bello.get("/").text and "I resign" in ngozi.get("/").text


def test_a_link_cannot_delete(ngozi):
    assert ngozi.get("/notes/2/delete").status_code == 405
    assert "Order gloves" in ngozi.get("/").text


def test_notes_are_only_text(ngozi):
    ngozi.post("/notes", data={"text": "<script>alert(1)</script>"})
    page = ngozi.get("/").text
    assert "<script>" not in page and "&lt;script&gt;" in page


@pytest.mark.parametrize("method,address", [("get", "/"), ("get", "/notes/1"), ("post", "/notes"), ("post", "/notes/1/edit"), ("post", "/notes/1/delete")])
def test_strangers(app, method, address):
    r = getattr(app.test_client(), method)(address, data={"text": "x"} if method == "post" else None)
    assert r.status_code in (302, 303) and r.headers["Location"] == "/login"

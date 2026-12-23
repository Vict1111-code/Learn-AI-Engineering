import re

import pytest
from flask import session
from solution import create_app

USERS = {"ngozi": "four tired goats sing", "bello": "every monday it rains"}


def password_ok(name, password):
    return USERS.get(name) == password


@pytest.fixture
def app(monkeypatch):
    monkeypatch.delenv("NOTES_SECRET", raising=False)
    return create_app(password_ok)


@pytest.fixture
def browser(app):
    return app.test_client()


def login(browser, name="ngozi", password=None):
    return browser.post("/login", data={"name": name, "password": USERS.get(name) if password is None else password})


def goes_to(r, where):
    return r.status_code in (302, 303) and r.headers["Location"] == where


def test_strangers_are_sent_to_the_login(browser):
    assert goes_to(browser.get("/"), "/login")


def test_the_form(browser):
    html = browser.get("/login").text
    assert re.search(r"<form[^>]*method=[\"']?post", html, re.I) and re.search(r"<input[^>]*name=[\"']name[\"']", html)
    field = re.search(r"<input[^>]*name=[\"']password[\"'][^>]*>", html)
    assert field and re.search(r"type=[\"']password[\"']", field[0]), "nobody should read the password over a shoulder"


def test_login_and_logout(browser):
    assert goes_to(login(browser), "/")
    assert "Signed in as ngozi" in browser.get("/").text
    assert goes_to(browser.post("/logout"), "/login")
    assert goes_to(browser.get("/"), "/login")


def test_logout_is_a_form_and_never_a_link(browser):
    login(browser)
    assert re.search(r"<form[^>]*action=[\"']/logout[\"']", browser.get("/").text)
    assert browser.get("/logout").status_code == 405
    assert "Signed in as ngozi" in browser.get("/").text


def test_one_message_for_every_mistake(browser):
    wrong, unknown = login(browser, password="wrong"), login(browser, name="nobody", password="wrong")
    for r in (wrong, unknown, browser.post("/login", data={})):
        assert r.status_code == 401 and "Wrong name or password." in r.text
    assert wrong.text.replace("ngozi", "") == unknown.text.replace("nobody", ""), "the two pages must not differ"
    assert goes_to(browser.get("/"), "/login")


def test_the_typed_password_is_not_sent_back(browser):
    assert "my-secret-typo" not in login(browser, password="my-secret-typo").text


def test_the_typed_name_is_harmless(browser):
    r = login(browser, name='"><script>alert(1)</script>', password="x")
    assert "<script>" not in r.text


def test_two_browsers_are_two_people(app):
    a, b = app.test_client(), app.test_client()
    login(a, "ngozi")
    login(b, "bello")
    assert "Signed in as ngozi" in a.get("/").text and "Signed in as bello" in b.get("/").text


def test_cookie_settings(browser):
    cookie = login(browser).headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie


def test_the_password_is_not_in_the_session(app):
    with app.test_client() as c:
        login(c)
        assert USERS["ngozi"] not in str(dict(session))


def test_old_session_is_cleared(app):
    with app.test_client() as c:
        with c.session_transaction() as s:
            s["left_over"] = "from before"
        login(c)
        assert "left_over" not in session


def test_the_key_is_random_or_comes_from_outside(monkeypatch):
    monkeypatch.delenv("NOTES_SECRET", raising=False)
    a, b = create_app(password_ok).secret_key, create_app(password_ok).secret_key
    assert a != b and len(a) >= 32, "without NOTES_SECRET, every start needs a new random key"
    monkeypatch.setenv("NOTES_SECRET", "k" * 40)
    assert create_app(password_ok).secret_key == "k" * 40

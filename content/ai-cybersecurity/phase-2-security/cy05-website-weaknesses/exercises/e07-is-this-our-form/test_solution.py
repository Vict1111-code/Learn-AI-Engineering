import hmac

import pytest
from flask import Flask, render_template_string, session
from solution import protect, safe_next


@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test"
    app.done = []
    protect(app)

    @app.get("/")
    def form():
        return render_template_string("{{ csrf_token() }}")

    @app.get("/twice")
    def twice():
        return render_template_string("{{ csrf_token() }} {{ csrf_token() }}")

    @app.get("/plain")
    def plain():
        return "no form here"

    @app.route("/delete", methods=["POST", "PUT", "PATCH", "DELETE"])
    def delete():
        app.done.append(1)
        return "done"
    return app


def test_our_own_form_works(app):
    c = app.test_client()
    token = c.get("/").text
    assert c.post("/delete", data={"csrf": token}).status_code == 200 and app.done == [1]


def test_the_header_works_too(app):
    c = app.test_client()
    assert c.post("/delete", headers={"X-CSRF-Token": c.get("/").text}).status_code == 200


def test_the_value_is_long_and_stays(app):
    c = app.test_client()
    token = c.get("/").text
    a, b = c.get("/twice").text.split()
    assert len(token) >= 32 and token == a == b
    c.post("/delete", data={"csrf": token})
    assert c.get("/").text == token


def test_everybody_has_another_value(app):
    assert len({app.test_client().get("/").text for _ in range(5)}) == 5


@pytest.mark.parametrize("sent", [{}, {"csrf": ""}, {"csrf": "wrong"}, {"csrf": "é✓"}, {"token": "x"}])
def test_forged_forms_change_nothing(app, sent):
    c = app.test_client()
    c.get("/")
    assert c.post("/delete", data=sent).status_code == 400 and app.done == []


def test_the_value_of_somebody_else(app):
    mine, other = app.test_client(), app.test_client()
    mine.get("/")
    assert mine.post("/delete", data={"csrf": other.get("/").text}).status_code == 400 and app.done == []


@pytest.mark.parametrize("sent", [{}, {"csrf": ""}, {"csrf": "None"}])
def test_two_empty_values_are_not_equal(app, sent):
    assert app.test_client().post("/delete", data=sent).status_code == 400
    c = app.test_client()
    with c.session_transaction() as s:
        s["csrf"] = ""
    assert c.post("/delete", data=sent).status_code == 400 and app.done == []


@pytest.mark.parametrize("method", ["put", "patch", "delete", "post"])
def test_every_method_that_changes_something(app, method):
    c = app.test_client()
    c.get("/")
    assert getattr(c, method)("/delete").status_code == 400 and app.done == []


def test_reading_needs_nothing(app):
    c = app.test_client()
    assert c.get("/plain").status_code == 200 == c.head("/plain").status_code and c.options("/plain").status_code == 200


def test_constant_time(app, monkeypatch):
    calls, real = [], hmac.compare_digest
    import solution
    for module in (hmac, solution):
        if hasattr(module, "compare_digest"):
            monkeypatch.setattr(module, "compare_digest", lambda *a: calls.append(a) or real(*a))
    c = app.test_client()
    token = c.get("/").text
    calls.clear()
    c.post("/delete", data={"csrf": "x" * len(token)})
    assert any(token.encode() in a for a in calls), "use hmac.compare_digest"


@pytest.mark.parametrize("target", ["/", "/bookings", "/bookings?day=2&sort=name", "/a//b", "/é"])
def test_our_own_pages(target):
    assert safe_next(target) == target


@pytest.mark.parametrize("target", ["", None, "bookings", "https://example.org/", "HTTPS://example.org", "//example.org", "///example.org", "/\\example.org", "\\\\example.org",
                                    " /bookings", "/a\nb", "/\t/example.org", "mailto:a@example.org"])
def test_everything_else_goes_home(target):
    assert safe_next(target) == "/"

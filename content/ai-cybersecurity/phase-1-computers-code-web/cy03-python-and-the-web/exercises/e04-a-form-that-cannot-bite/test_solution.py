from html.parser import HTMLParser

import pytest
from solution import create_app


class Page(HTMLParser):
    """Reads a page the way a browser does: tags, attributes and visible text."""
    def __init__(self, html):
        super().__init__()
        self.tags, self.text = [], ""
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text += data

    def field(self, name):
        return next(a for _, a in self.tags if a.get("name") == name)


@pytest.fixture
def browser():
    return create_app().test_client()


def send(browser, name="Ada", message="Is my result ready?", **kw):
    return browser.post("/", data={"name": name, "message": message}, **kw)


def test_the_form(browser):
    page = Page(browser.get("/").text)
    form = next(a for t, a in page.tags if t == "form")
    assert form.get("method", "").lower() == "post"
    assert page.field("name") is not None and page.field("message") is not None


def test_send_redirects_and_shows(browser):
    r = send(browser)
    assert r.status_code in (302, 303) and r.headers["Location"] == "/"
    assert "Ada" in Page(browser.get("/").text).text and "Is my result ready?" in browser.get("/").text


def test_newest_first(browser):
    send(browser, message="first one")
    send(browser, message="second one")
    text = browser.get("/").text
    assert text.index("second one") < text.index("first one")


def test_spaces_are_removed(browser):
    assert send(browser, name="   ", message="hello").status_code == 400
    send(browser, name="  Ada  ")
    assert "  Ada" not in Page(browser.get("/").text).text


@pytest.mark.parametrize("name,message,ok", [
    ("a" * 40, "m", True), ("a" * 41, "m", False), ("", "m", False),
    ("a", "m" * 500, True), ("a", "m" * 501, False), ("a", "", False),
])
def test_edges(browser, name, message, ok):
    assert (send(browser, name, message).status_code < 400) == ok


def test_missing_fields_are_not_a_crash(browser):
    assert browser.post("/", data={}).status_code == 400
    assert browser.post("/", data={"name": "Ada"}).status_code == 400


def test_a_refused_message_is_not_saved_but_stays_in_the_form(browser):
    r = send(browser, name="Ada", message="m" * 501)
    page = Page(r.text)
    assert page.field("name").get("value") == "Ada" and "m" * 501 in page.text
    assert "m" * 501 not in browser.get("/").text


@pytest.mark.parametrize("bad", ["<script>alert(1)</script>", "<img src=x onerror=alert(1)>", "</p><h1>Hacked</h1>"])
def test_typed_html_is_only_text(browser, bad):
    before = [t for t, _ in Page(browser.get("/").text).tags]
    send(browser, name=bad, message=bad)
    page = Page(browser.get("/").text)
    assert page.text.count(bad) >= 2, "it must be visible exactly as it was typed"
    assert not {"script", "img"} & {t for t, _ in page.tags} and [t for t, _ in page.tags].count("h1") == before.count("h1")


@pytest.mark.parametrize("bad", ['x" onmouseover="alert(1)', "x onmouseover=alert(1)", "x' onmouseover='alert(1)"])
def test_typed_text_cannot_leave_its_attribute(browser, bad):
    page = Page(send(browser, name=bad, message="").text)
    assert "onmouseover" not in page.field("name") and page.field("name").get("value") == bad


def test_typed_text_cannot_close_the_textarea(browser):
    page = Page(send(browser, name="", message="</textarea><script>alert(1)</script>").text)
    assert "script" not in {t for t, _ in page.tags}


def test_typed_text_is_not_a_template(browser):
    send(browser, message="{{ 7 * 7 }}")
    assert "{{ 7 * 7 }}" in browser.get("/").text


def test_each_app_starts_empty(browser):
    send(browser, message="only in the first")
    assert "only in the first" not in create_app().test_client().get("/").text

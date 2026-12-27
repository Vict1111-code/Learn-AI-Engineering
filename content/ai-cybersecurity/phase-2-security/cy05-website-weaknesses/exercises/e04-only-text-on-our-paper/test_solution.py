import json
import re
from html.parser import HTMLParser

import pytest
from solution import create_app

MARKER = "<i class=marker>hello</i>"
FIELD = 'x"><i class="marker">hello</i>'
SPACE = "x class=marker"


class Page(HTMLParser):
    """Reads a page as a browser does."""
    def __init__(self, html):
        super().__init__()
        self.tags, self.text, self.script, self._in = [], "", "", False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self._in = tag == "script"

    def handle_endtag(self, tag):
        self._in = False

    def handle_data(self, data):
        if self._in:
            self.script += data
        else:
            self.text += data

    @property
    def clean(self):
        return not any("marker" in str(a.get("class", "")) or t == "i" for t, a in self.tags)

    def links(self):
        return [a.get("href") for t, a in self.tags if t == "a"]


def show(motto="I like tea", website="https://ada.example/me", name="ngozi", address=None):
    r = create_app({name: {"motto": motto, "website": website}}).test_client().get(address or f"/p/{name}")
    return r, Page(r.text)


def test_the_normal_page():
    r, page = show()
    assert r.status_code == 200 and "ngozi" in page.text and "I like tea" in page.text and page.links() == ["https://ada.example/me"]


@pytest.mark.parametrize("motto", [MARKER, FIELD, "I <3 my job", "Tom & Jerry", 'She said "yes"', "it's fine", "{{ 7 * 7 }}", "</script>" + MARKER])
def test_the_motto_is_only_text(motto):
    _, page = show(motto=motto)
    assert page.clean and motto in page.text, "it must be visible exactly as it was typed"


@pytest.mark.parametrize("motto", ["I like tea", 'She said "yes"', "it's fine", "a \\ b", "</script>" + MARKER, "<!-- x", "line\nbreak", "é ✓"])
def test_the_script_stays_valid(motto):
    _, page = show(motto=motto)
    data = re.search(r"const person = (\{.*\});", page.script, re.S)
    assert data, "the script was cut or is missing"
    got = json.loads(data[1])
    assert (got["name"], got["motto"]) == ("ngozi", motto)


@pytest.mark.parametrize("website", ["https://a.example", "HTTP://a.example/x?y=1&z=2", "https://a.example/" + FIELD])
def test_good_links(website):
    _, page = show(website=website)
    assert page.links() == [website] and page.clean


@pytest.mark.parametrize("website", ["", "a.example", "//a.example", "mailto:ada@a.example", "file:///etc/hostname", "httpx://a.example", "http:", "https:///x", " data:text/plain,hello", "http://[broken", SPACE, FIELD])
def test_everything_else_is_not_a_link(website):
    r, page = show(website=website)
    assert r.status_code == 200 and page.links() == [] and page.clean and website.strip() in page.text


def test_attributes_cannot_grow():
    _, page = show(website="https://a.example/ class=marker")
    assert page.clean and page.links() == ["https://a.example/ class=marker"]


def test_the_page_for_nobody():
    r, page = show(address="/p/" + MARKER.replace("/", "%2F").replace("%2Fi", "i"))
    assert r.status_code == 404 and page.clean and "<i class=marker>" in page.text


@pytest.mark.parametrize("q", [FIELD, SPACE, "o'z", "a&b=c"])
def test_the_search_field_keeps_the_words(q):
    r = create_app({}).test_client().get("/find", query_string={"q": q})
    page = Page(r.text)
    field = next(a for t, a in page.tags if t == "input" and a.get("name") == "q")
    assert field.get("value") == q and page.clean


def test_names_in_the_results():
    r = create_app({"ngozi": {}, "<i>x</i>": {}, "ada": {}}).test_client().get("/find?q=")
    page = Page(r.text)
    assert page.clean and all(n in page.text for n in ("ngozi", "<i>x</i>", "ada"))
    assert "ada" not in Page(create_app({"ngozi": {}, "ada": {}}).test_client().get("/find?q=ngo").text).text


@pytest.mark.parametrize("address", ["/p/ngozi", "/p/nobody", "/find?q=x", "/does/not/exist"])
def test_the_policy_is_on_every_answer(address):
    r, _ = show(address=address)
    policy = r.headers.get("Content-Security-Policy", "")
    for part in ("default-src 'self'", "object-src 'none'", "base-uri 'none'", "frame-ancestors 'none'"):
        assert part in policy
    assert "unsafe-inline" not in policy


def test_the_nonce_fits_and_is_always_new():
    client = create_app({"ngozi": {"motto": "x", "website": ""}}).test_client()
    seen = set()
    for _ in range(3):
        r = client.get("/p/ngozi")
        nonce = next(a.get("nonce") for t, a in Page(r.text).tags if t == "script")
        assert nonce and len(nonce) >= 16 and f"'nonce-{nonce}'" in r.headers["Content-Security-Policy"]
        seen.add(nonce)
    assert len(seen) == 3

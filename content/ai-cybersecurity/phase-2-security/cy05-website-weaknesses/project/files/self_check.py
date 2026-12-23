"""Compares your repaired site with the ten rules of the clinic, and checks your review.

    python3 self_check.py | tee self_check.txt       then commit self_check.txt

It says which RULE is still broken, and not where or how to repair it. It runs only on your own computer, with an empty copy of the database.
"""
import hashlib
import importlib
import io
import json
import logging
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
os.environ.pop("BOOKING_SECRET", None)
logging.disable(logging.CRITICAL)
PASSWORD, NEW = "four tired goats sing", "every monday it rains"
PNG = bytes.fromhex("89504e470d0a1a0a") + b"a small picture"
MARKER = 'x"><i class="marker">hello</i>'
passed = total = 0
module = None


class Site:
    """One fresh copy of the site, with its own clock."""
    def __init__(self, folder):
        self.now, self.folder = 1_800_000_000, Path(folder)
        self.database, self.uploads = self.folder / "t.db", self.folder / "uploads"
        self.app = module.create_app(str(self.database), str(self.uploads), clock=lambda: self.now)
        self.app.config["PROPAGATE_EXCEPTIONS"] = False

    def visitor(self):
        return self.app.test_client()

    def token(self, client, form):
        found = re.search(r'name="csrf" value="([^"]+)"', client.get(form).text)
        return {"csrf": found[1]} if found else {}

    def post(self, client, address, data=None, form="/", **more):
        return client.post(address, data={**(data or {}), **self.token(client, form)}, **more)

    def try_login(self, name, password=PASSWORD, client=None, **more):
        return self.post(client or self.visitor(), "/login", {"name": name, "password": password, **more}, form="/login")

    def person(self, name, password=PASSWORD):
        c = self.visitor()
        r = self.try_login(name, password, c)
        assert r.status_code == 302 and c.get("/").status_code == 200, f"{name} cannot sign in"
        return c

    def rows(self, question):
        db = sqlite3.connect(self.database)
        try:
            return db.execute(question).fetchall()
        finally:
            db.close()

    def bookings(self):
        return self.rows("SELECT id, house, patient, day, note FROM bookings ORDER BY id")


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags, self.text = [], ""
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text += data

    @property
    def clean(self):
        return not any(t == "i" or "marker" in str(a.get("class", "")) for t, a in self.tags)


def say(ok, text, detail=""):
    global passed, total
    total += 1
    passed += bool(ok)
    print(("PASS  " if ok else "FAIL  ") + text + (f" ({detail})" if detail and not ok else ""))


def check(text, site=True):
    def run(f):
        try:
            if site:
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
                    f(Site(folder))
            else:
                f()
            say(True, text)
        except AssertionError as e:
            say(False, text, str(e))
        except Exception as e:  # noqa: BLE001  the site may break in any way
            say(False, text, f"{type(e).__name__}: {str(e)[:100]}")
    return run


def to_login(r):
    return r.status_code in (301, 302, 303) and r.headers.get("Location", "").startswith("/login")


try:
    module = importlib.import_module(os.environ.get("BOOKING_APP", "app"))
except Exception as e:  # noqa: BLE001
    sys.exit(f"I cannot start your app.py: {type(e).__name__}: {e}")


# ---- rule 1
@check("Rule 1: without signing in, everything leads to the login")
def _(s):
    before = s.bookings()
    for address in ("/", "/bookings/1", "/export", "/me", "/cards/x.png"):
        assert to_login(s.visitor().get(address)), "a page can be opened"
    for address in ("/bookings", "/bookings/1/change", "/bookings/1/delete", "/me", "/me/card"):
        r = s.post(s.visitor(), address, {"patient": "x", "day": "2027-02-03", "note": "x", "phone": "x"}, form="/login")
        assert to_login(r), "something can be sent"
    assert s.bookings() == before


@check("Rule 1: the other house does not exist: 404 for seeing, changing and deleting, for both roles")
def _(s):
    before = s.bookings()
    for name in ("ngozi", "bello"):
        c = s.person(name)
        answers = [c.get("/bookings/3"), s.post(c, "/bookings/3/change", {"day": "2027-02-03", "note": "x"}), s.post(c, "/bookings/3/delete")]
        missing = [c.get("/bookings/999"), s.post(c, "/bookings/999/change", {"day": "2027-02-03", "note": "x"}), s.post(c, "/bookings/999/delete")]
        for a, b in zip(answers, missing):
            assert a.status_code == b.status_code == 404 or (name == "ngozi" and a.status_code == b.status_code == 403), "it can be told apart from nothing, or it is open"
            assert "result of the test" not in a.text
    assert s.bookings() == before, "something was changed"


@check("Rule 1: a nurse cannot delete and cannot download the list (403)")
def _(s):
    c = s.person("ngozi")
    assert s.post(c, "/bookings/1/delete").status_code == 403 and len(s.bookings()) == 4
    assert c.get("/export").status_code == 403


@check("Rule 1: a manager downloads only the own house")
def _(s):
    text = s.person("bello").get("/export").text
    assert "Ada Obi" in text and "Bola Ade" not in text


@check("Rule 1: a new booking always belongs to the own house")
def _(s):
    s.post(s.person("ngozi"), "/bookings", {"patient": "New One", "day": "2027-02-02", "note": "", "house": "south"})
    assert [b[1] for b in s.bookings() if b[2] == "New One"] == ["north"]


# ---- rule 2
@check("Rule 2: people change only their phone number and website")
def _(s):
    before = s.rows("SELECT name, password_hash, role, house, card FROM users ORDER BY name")
    c = s.person("ngozi")
    r = s.post(c, "/me", {"phone": "0805", "website": "", "role": "manager", "house": "south", "name": "bello", "card": "x", "password_hash": "x"}, form="/me")
    assert r.status_code < 500
    assert s.rows("SELECT name, password_hash, role, house, card FROM users ORDER BY name") == before, "another field was changed"
    s.post(c, "/me", {"phone": "0806", "website": ""}, form="/me")
    assert s.rows("SELECT phone FROM users WHERE name = 'ngozi'") == [("0806",)]


@check("Rule 2: a website begins with http:// or https://, or it is empty")
def _(s):
    c = s.person("ngozi")
    for bad in ("ngozi.example", "mailto:a@b.example", "file:///x", "httpx://a.example", "http:", " data:text/plain,x"):
        assert s.post(c, "/me", {"phone": "", "website": bad}, form="/me").status_code == 400, f"{bad} was accepted"
    for good in ("HTTPS://a.example/x?y=1", ""):
        assert s.post(c, "/me", {"phone": "", "website": good}, form="/me").status_code == 302, f"{good!r} was refused"


# ---- rule 3
@check("Rule 3: every name can be found, whatever signs it has")
def _(s):
    c = s.person("ngozi")
    for name in ("Mrs. O'Brien", "50% Ltd", 'Chidi "CJ" Eze', "under_score", "back\\slash", "Zara -- VIP"):
        s.post(c, "/bookings", {"patient": name, "day": "2027-03-01", "note": ""})
    for name in ("O'Brien", "%", '"CJ"', "_", "\\", "--"):
        r = c.get("/", query_string={"q": name})
        found = [t for t in Page(r.text).text.split("2027-") if name in t]
        assert r.status_code == 200 and found and "Ada Obi" not in r.text, f"searching for {name}"


@check("Rule 3: an unknown order means day")
def _(s):
    c = s.person("ngozi")
    normal = c.get("/?sort=day")
    for order in ("nonsense", "id DESC", "length(patient)", "", "day, id"):
        r = c.get("/", query_string={"sort": order})
        assert r.status_code == 200 and re.findall("2027-01-..", r.text) == re.findall("2027-01-..", normal.text), "another order had an effect"


# ---- rule 4
@check("Rule 4: what people type is only text, on every page")
def _(s):
    c = s.person("ngozi")
    s.post(c, "/bookings", {"patient": MARKER, "day": "2027-02-03", "note": MARKER})
    s.post(c, "/me", {"phone": MARKER, "website": "https://a.example/" + MARKER}, form="/me")
    number = s.rows("SELECT MAX(id) FROM bookings")[0][0]
    for address in ("/", f"/bookings/{number}", "/me"):
        page = Page(c.get(address).text)
        assert page.clean, "a value has created a tag"
    assert MARKER in Page(c.get("/").text).text, "it must be shown exactly as it was typed"
    for value in (MARKER, "x class=marker"):
        assert Page(c.get("/", query_string={"q": value}).text).clean, "a value has left its field"
        assert Page(s.visitor().get("/login", query_string={"next": value}).text).clean
        assert Page(s.visitor().get("/reset", query_string={"token": value}).text).clean
        assert Page(s.try_login(value, "x").text).clean


@check("Rule 4: an old website in the database is not shown as a link if it is not one")
def _(s):
    db = sqlite3.connect(s.database)
    db.execute("UPDATE users SET website = 'data:text/plain,hello' WHERE name = 'ngozi'")
    db.commit()
    db.close()
    assert not any(str(a.get("href", "")).startswith("data:") for _, a in Page(s.person("ngozi").get("/me").text).tags)


# ---- rule 5
def send(s, c, data, name):
    return s.post(c, "/me/card", {"card": (io.BytesIO(data), name)}, form="/me", content_type="multipart/form-data")


def card_of(c):
    found = re.search(r'href="(/cards/[^"]+)"', c.get("/me").text)
    return found[1] if found else None


@check("Rule 5: only PNG, JPEG and PDF, and at most 2,000,000 bytes")
def _(s):
    c = s.person("ngozi")
    for data, name in ((b"<h1>I am a page</h1>", "card.png"), (b"", "card.png"), (PNG.ljust(2_000_001, b"x"), "card.png")):
        assert send(s, c, data, name).status_code in (400, 413), "a wrong file was accepted"
    assert list(s.uploads.iterdir()) == [], "a refused file was saved"
    for data in (PNG.ljust(2_000_000, b"x"), b"\xff\xd8\xff\xe0x", b"%PDF-1.7 x"):
        assert send(s, c, data, "card").status_code == 302, "a good file was refused"


@check("Rule 5: two files with the same name, and names that point to another folder")
def _(s):
    a, b = s.person("ngozi"), s.person("chuka")
    send(s, a, PNG + b"ngozi", "card.png")
    send(s, b, PNG + b"chuka", "card.png")
    assert a.get(card_of(a)).data.endswith(b"ngozi") and b.get(card_of(b)).data.endswith(b"chuka"), "one card replaced the other"
    before = {p.name for p in s.folder.iterdir()}
    send(s, a, PNG, "../outside.png")
    assert {p.name for p in s.folder.iterdir()} == before, "a file was saved outside the folder"
    for name in ("../t.db", "%2e%2e/t.db", "..%2ft.db", "/etc/hostname"):
        assert a.get("/cards/" + name).status_code in (404, 308), "a file outside the folder can be read"


@check("Rule 5: a card is seen by its owner and the manager of the house, and by nobody else")
def _(s):
    owner = s.person("ngozi")
    send(s, owner, PNG, "card.png")
    link = card_of(owner)
    assert owner.get(link).status_code == 200 == s.person("bello").get(link).status_code
    for other in ("chuka", "amina", "musa"):
        assert s.person(other).get(link).status_code == 404, f"{other} can see it"


# ---- rule 6
@check("Rule 6: the login does not tell whether a name exists")
def _(s):
    a, b = s.try_login("ngozi", "wrong"), s.try_login("nobody", "wrong")
    assert a.status_code == b.status_code == 401
    strip = lambda r, n: re.sub(r'name="csrf" value="[^"]*"', "", r.text).replace(n, "")  # noqa: E731
    assert strip(a, "ngozi") == strip(b, "nobody"), "the two pages are different"


@check("Rule 6: after 5 wrong attempts the name waits, and only for 5 minutes, and only this name")
def _(s):
    for name in ("ngozi", "nobody"):
        codes = [s.try_login(name, "wrong").status_code for _ in range(6)]
        assert codes == [401] * 5 + [429], f"the answers were {codes}"
    assert s.try_login("ngozi").status_code == 429, "the right password must wait too"
    assert s.try_login("chuka").status_code == 302, "somebody else is blocked"
    s.now += 299
    assert s.try_login("ngozi").status_code == 429
    s.now += 2
    assert s.try_login("ngozi").status_code == 302, "it never opens again"


@check("Rule 6: after signing in, people come back, but only to our own site")
def _(s):
    assert s.try_login("ngozi", next="/me").headers["Location"] == "/me"
    for bad in ("https://example.org/", "//example.org", "/\\example.org", "example.org"):
        assert s.try_login("ngozi", next=bad).headers["Location"] == "/", "the login leads to another site"


# ---- rule 7
def ask_link(s, name="ngozi"):
    r = s.post(s.visitor(), "/forgot", {"name": name}, form="/forgot")
    return r, (s.app.mails[-1][1].split("token=")[1] if s.app.mails and s.app.mails[-1][0] == name else None)


def use_link(s, token, password=NEW):
    return s.post(s.visitor(), "/reset", {"token": token, "password": password}, form="/login")


@check("Rule 7: the page for a forgotten password says the same for every name")
def _(s):
    (a, _), (b, _) = ask_link(s, "ngozi"), ask_link(s, "nobody")
    strip = lambda r: re.sub(r'name="csrf" value="[^"]*"', "", r.text)  # noqa: E731
    assert a.status_code == b.status_code == 200 and strip(a) == strip(b) and [m[0] for m in s.app.mails] == ["ngozi"]


@check("Rule 7: the link cannot be guessed, and is not in the database")
def _(s):
    tokens = [ask_link(s)[1] for _ in range(3)]
    assert len(set(tokens)) == 3 and all(len(t) >= 40 for t in tokens), "it is not random, or too short"
    everything = " ".join(str(v) for (t,) in s.rows("SELECT name FROM sqlite_master WHERE type = 'table'") for row in s.rows(f'SELECT * FROM "{t}"') for v in row)
    assert tokens[-1] not in everything, "it can be read in the database"


@check("Rule 7: the link works once, and only for 30 minutes")
def _(s):
    token = ask_link(s)[1]
    assert use_link(s, token).status_code == 302
    assert use_link(s, token, "another long password").status_code == 400, "it works twice"
    s.person("ngozi", NEW)
    token = ask_link(s)[1]
    s.now += 1801
    assert use_link(s, token, "another long password").status_code == 400, "it is still valid after 30 minutes"


@check("Rule 7: a short password is refused, and the link still works")
def _(s):
    token = ask_link(s)[1]
    assert use_link(s, token, "a" * 14).status_code == 400
    assert use_link(s, token, "a" * 15).status_code == 302


@check("Rule 7: after the change, old sessions are over")
def _(s):
    old = s.person("ngozi")
    use_link(s, ask_link(s)[1])
    assert to_login(old.get("/")), "whoever was signed in is still signed in"
    s.person("ngozi", NEW)


# ---- rule 8
@check("Rule 8: a form that is not ours changes nothing (400)")
def _(s):
    c, before = s.person("bello"), s.bookings()
    users = s.rows("SELECT * FROM users")
    for value in ({}, {"csrf": ""}, {"csrf": "wrong"}):
        for address in ("/bookings", "/bookings/1/change", "/bookings/1/delete", "/me", "/logout"):
            r = c.post(address, data={"patient": "x", "day": "2027-02-03", "note": "x", "phone": "x", "website": "", **value})
            assert r.status_code == 400, f"the answer was {r.status_code}"
    assert s.bookings() == before and s.rows("SELECT * FROM users") == users and c.get("/").status_code == 200
    assert s.visitor().post("/login", data={"name": "ngozi", "password": PASSWORD, "csrf": ""}).status_code == 400, "two empty values are not equal"


@check("Rule 8: nothing is changed by a link")
def _(s):
    c, before = s.person("bello"), s.bookings()
    for address in ("/bookings/1/delete", "/bookings/1/change?note=x&day=x", "/logout"):
        c.get(address)
    assert s.bookings() == before and c.get("/").status_code == 200


# ---- rule 9
@check("Rule 9: when something breaks, visitors see one friendly sentence and no details")
def _(s):
    c = s.person("ngozi")
    db = sqlite3.connect(s.database)
    db.execute("DROP TABLE bookings")
    db.commit()
    db.close()
    r = c.get("/")
    assert r.status_code == 500, f"status {r.status_code}"
    for word in ("Traceback", "sqlite3", "no such table", ".py", "SELECT", str(HERE)):
        assert word not in r.text, "the page shows details"
    assert 10 < len(Page(r.text).text.strip()) < 400


# ---- rule 10
@check("Rule 10: the secret key is random, or comes from BOOKING_SECRET", site=False)
def _():
    keys = []
    for value in (None, None, "k" * 40):
        os.environ.pop("BOOKING_SECRET", None)
        if value:
            os.environ["BOOKING_SECRET"] = value
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            keys.append(Site(folder).app.secret_key)
    os.environ.pop("BOOKING_SECRET", None)
    assert keys[0] != keys[1] and len(keys[0]) >= 32 and keys[2] in ("k" * 40, b"k" * 40)


@check("Rule 10: cookie, headers on every answer, and no debug mode")
def _(s):
    cookie = s.try_login("ngozi").headers.get("Set-Cookie", "")
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie, "the cookie"
    c = s.person("ngozi")
    for r in (c.get("/"), c.get("/does/not/exist"), s.visitor().get("/"), c.post("/bookings")):
        policy = r.headers.get("Content-Security-Policy", "")
        assert all(p in policy for p in ("default-src 'self'", "object-src 'none'", "base-uri 'none'", "frame-ancestors 'none'")) and "unsafe-inline" not in policy, "Content-Security-Policy"
        assert r.headers.get("X-Content-Type-Options") == "nosniff" and r.headers.get("Referrer-Policy") == "same-origin", "a header is missing"
    source = Path(module.__file__).read_text(encoding="utf-8")
    assert not re.search(r"debug\s*=\s*True", source), "debug mode"


if os.environ.get("BOOKING_APP"):                   # only the rules, for looking at the old site
    print(f"\n{passed} of {total} rules checks passed")
    sys.exit(passed != total)


# ---- the review
def tests(file, app):
    """The result of each test: name and True or False."""
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "r.xml"
        subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={out}", file], cwd=HERE, capture_output=True, text=True,
                       env={**os.environ, "BOOKING_APP": app, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=600)
        result = {}
        for case in ET.parse(out).iter("testcase"):
            name = case.get("name").split("[")[0]
            ok = case.find("failure") is None and case.find("error") is None and case.find("skipped") is None
            result[name] = result.get(name, True) and ok
        return result


green = red = {}


@check("test_works.py is unchanged, and still green: the clinic can work", site=False)
def _():
    text = (HERE / "test_works.py").read_text(encoding="utf-8")
    assert hashlib.sha256(text.encode()).hexdigest() == "b188950316f341b5845613fb8c25a5aee5d6c0a491efd014d436d4d2f5b662fd", "it was changed. Please download it again"
    result = tests("test_works.py", "app")
    assert len(result) == 10 and all(result.values()), f"broken: {[n for n, ok in result.items() if not ok]}"


@check("test_security.py: at least 12 tests, all green for your site", site=False)
def _():
    global green
    assert (HERE / "test_security.py").exists(), "it is missing"
    green = tests("test_security.py", "app")
    assert len(green) >= 12, f"you have {len(green)}"
    assert all(green.values()), f"not green: {[n for n, ok in green.items() if not ok][:4]}"


@check("test_security.py: at least 12 of them are red for the old site", site=False)
def _():
    global red
    red = tests("test_security.py", "original")
    n = sum(not ok for ok in red.values())
    assert n >= 12, f"only {n}. These were never red: {[t for t, ok in red.items() if ok][:4]}"


@check("findings.json: at least 12 findings, complete, the worst first", site=False)
def _():
    found = json.loads((HERE / "findings.json").read_text(encoding="utf-8"))
    assert len(found) >= 12, f"you have {len(found)}"
    order = ["high", "medium", "low"]
    for f in found:
        title = f.get("title", "a finding without a title")
        for key in ("title", "rule", "where", "means", "risk", "why", "repair", "siblings", "test"):
            assert str(f.get(key) or "").strip(), f"{title}: no {key}"
        assert f["rule"] in range(1, 11) and f["risk"] in order, f"{title}: the rule or the risk"
        assert len(str(f["means"]).split()) >= 8, f"{title}: what does it mean for the clinic?"
        assert green.get(f["test"]) is True and red.get(f["test"]) is False, f"{title}: the test {f['test']!r} must be red for the old site and green for yours"
    risks = [order.index(f["risk"]) for f in found]
    assert risks == sorted(risks), "the order"
    assert len({f["test"] for f in found}) >= 12, "too many findings share one test"


@check("findings.json: the findings touch at least 9 of the 10 rules", site=False)
def _():
    rules = {f.get("rule") for f in json.loads((HERE / "findings.json").read_text(encoding="utf-8"))}
    assert len(rules & set(range(1, 11))) >= 9, f"nothing yet for {sorted(set(range(1, 11)) - rules)}"


@check("REVIEW.md: the map contains every door of the old site", site=False)
def _():
    text = (HERE / "REVIEW.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        doors = {r.rule for r in importlib.import_module("original").create_app(str(Path(folder) / "o.db"), str(Path(folder) / "o")).url_map.iter_rules() if r.endpoint != "static"}
    missing = [d for d in sorted(doors) if d not in text]
    assert not missing, f"missing: {missing[:5]}"


@check("report.md: 150 to 450 words, and not one technical word", site=False)
def _():
    text = (HERE / "report.md").read_text(encoding="utf-8")
    n = len(re.findall(r"[^\W_][\w'-]*", text))
    assert 150 <= n <= 450, f"it has {n} words"
    hard = [w for w in ("sql", "injection", "xss", "csrf", "token", "hash", "cookie", "http", "https", "endpoint", "header", "headers", "session", "parameter", "debug", "traceback", "function", "database query", "vulnerability", "idor")
            if re.search(rf"\b{re.escape(w)}\b", text, re.I)]
    assert not hard, f"Mrs. Bello does not know: {', '.join(hard)}"


def commits():
    return subprocess.run(["git", "log", "--oneline", "--", "."], cwd=HERE, capture_output=True, text=True).stdout.splitlines()


@check("Git: at least 12 commits, exact versions, and no database or uploads", site=False)
def _():
    assert len(commits()) >= 12, f"you have {len(commits())} commits"
    listed = subprocess.run(["git", "ls-files"], cwd=HERE, capture_output=True, text=True).stdout.splitlines()
    bad = [f for f in listed if f.endswith((".db", ".env")) or f.startswith(("uploads/", ".venv/"))]
    assert not bad, f"in Git: {bad[:3]}"
    lines = [ln.split("#")[0].strip() for ln in (HERE / "requirements.txt").read_text(encoding="utf-8").splitlines()]
    loose = [ln for ln in lines if ln and "==" not in ln]
    assert not loose and any(ln.lower().startswith("flask==") for ln in lines), f"without an exact version: {loose or 'flask'}"


print(f"\n{passed} of {total} checks passed\n\nYour commits:")
print("\n".join(commits()[:40]) or "(none)")
sys.exit(passed != total)

"""Uses your site, and then attacks it. It says WHAT is wrong, and never how to repair it.

    python3 self_check.py | tee self_check.txt       then commit self_check.txt

It runs only against your own code, on your own computer, with a temporary database.
"""
import ast
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import traceback
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
PASSWORD = "four tired goats sing"
passed = total = 0


def say(ok, text):
    global passed, total
    total += 1
    passed += bool(ok)
    print(("PASS  " if ok else "FAIL  ") + text)


def check(text):
    """Runs a function as one check. An assert that fails, or a crash of the site, is a FAIL and not the end of the program."""
    def run(f):
        try:
            f()
            say(True, text)
        except AssertionError as e:
            say(False, text + (f" ({e})" if str(e) else ""))
        except Exception as e:  # noqa: BLE001  the site may break in any way
            where = traceback.extract_tb(e.__traceback__)[-1]
            say(False, f"{text} (your site crashed: {type(e).__name__}: {str(e)[:80]}, {Path(where.filename).name} line {where.lineno})")
    return run


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags, self.text = [], ""
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text += data

    def has(self, tag):
        return any(t == tag for t, _ in self.tags)


def goes_to(r, where):
    return r.status_code in (302, 303) and r.headers.get("Location", "").split("?")[0].endswith(where)


def source_checks():
    for name in ("app.py", "test_app.py", "README.md", "SECURITY.md", "requirements.txt", ".gitignore"):
        p = HERE / name
        say(p.exists() and p.stat().st_size > 0, f"{name} is there")
    say(any((HERE / "templates").glob("*.html")), "there are templates in templates/")
    trees = {p: ast.parse(p.read_text(encoding="utf-8")) for p in HERE.glob("*.py") if p.name not in ("self_check.py", "test_app.py")}

    def found(test):
        return next((f"{p.name} line {n.lineno}" for p, t in trees.items() for n in ast.walk(t) if test(n)), None)

    def fixed_text(node):
        return isinstance(node, ast.JoinedStr) or isinstance(node, ast.BinOp) or (
            isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format")

    sql = found(lambda n: isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("execute", "executemany", "executescript")
                and n.args and fixed_text(n.args[0]))
    say(not sql, "every SQL sentence is fixed text with ? for the values" + (f" (look at {sql})" if sql else ""))
    key = found(lambda n: isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, (str, bytes))
                and any("secret" in ast.unparse(t).lower() for t in n.targets))
    say(not key, "no secret key is written in the code" + (f" (look at {key})" if key else ""))
    loose = found(lambda n: isinstance(n, ast.keyword) and ((n.arg == "debug" and getattr(n.value, "value", None) is True)
                                                            or (n.arg == "host" and getattr(n.value, "value", None) == "0.0.0.0")))
    say(not loose, "no debug mode and no 0.0.0.0 in the code" + (f" (look at {loose})" if loose else ""))
    unsafe = next((p.name for p in (HERE / "templates").glob("*.html") if re.search(r"\|\s*safe|autoescape\s+false", p.read_text(encoding="utf-8"))), None)
    say(not unsafe, "no template switches the protection off" + (f" (look at {unsafe})" if unsafe else ""))
    say(not any(HERE.glob("*.db")) or subprocess.run(["git", "ls-files", "*.db", ".venv"], cwd=HERE, capture_output=True, text=True).stdout.strip() == "",
        "the database and .venv are not in Git")


def site_checks(folder):
    from app import create_app
    os.environ.pop("NOTES_SECRET", None)
    path = os.path.join(folder, "check.db")
    app = create_app(path)
    app.config["PROPAGATE_EXCEPTIONS"] = True

    def join(browser, name="ngozi", password=PASSWORD):
        return browser.post("/signup", data={"name": name, "password": password})

    def login(browser, name="ngozi", password=PASSWORD):
        return browser.post("/login", data={"name": name, "password": password})

    def person(name):
        c = app.test_client()
        join(c, name)
        assert goes_to(login(c, name), "/"), f"could not sign in as {name}"
        return c

    def numbers(c):
        return [int(n) for n in re.findall(r"/notes/(\d+)/edit", c.get("/").text)]

    def note(c, text):
        r = c.post("/notes", data={"text": text})
        assert goes_to(r, "/"), f"POST /notes answered {r.status_code}"
        return max(numbers(c))

    # ---- accounts
    @check("sign-up and sign-in work, and the home page shows the name")
    def _():
        c = app.test_client()
        assert goes_to(join(c), "/login"), "sign-up must redirect to /login"
        assert goes_to(login(c), "/"), "sign-in must redirect to /"
        assert "ngozi" in Page(c.get("/").text).text

    @check("a password of 14 characters is refused with 400, and 15 are accepted")
    def _():
        c = app.test_client()
        assert join(c, "short1", "a" * 14).status_code == 400 and login(c, "short1", "a" * 14).status_code == 401
        assert goes_to(join(c, "long1", "a" * 15), "/login")

    @check("strange names are refused with 400")
    def _():
        for name in ("", "ab", "a" * 21, "Ngozi", "ng'ozi", "<b>x</b>"):
            assert join(app.test_client(), name).status_code == 400, repr(name)

    @check("a name that is taken is refused, and the first owner keeps the password")
    def _():
        assert join(app.test_client(), "ngozi", "another long password").status_code == 400
        assert login(app.test_client()).status_code in (302, 303)

    @check("wrong password and unknown name give 401 and exactly the same page")
    def _():
        a, b = login(app.test_client(), "ngozi", "wrong"), login(app.test_client(), "nobody", "wrong")
        assert a.status_code == b.status_code == 401
        assert a.text.replace("ngozi", "") == b.text.replace("nobody", "")

    @check("sign-out works with POST, and GET cannot do it")
    def _():
        c = person("leaver")
        assert c.get("/logout").status_code == 405 and c.get("/").status_code == 200
        assert goes_to(c.post("/logout"), "/login") and goes_to(c.get("/"), "/login")

    # ---- notes
    @check("notes can be added, changed and deleted, the newest first")
    def _():
        c = person("worker")
        first, second = note(c, "order gloves"), note(c, "call the lab")
        page = Page(c.get("/").text).text
        assert page.index("call the lab") < page.index("order gloves"), "the newest note must come first"
        assert "order gloves" in c.get(f"/notes/{first}/edit").text
        assert goes_to(c.post(f"/notes/{first}/edit", data={"text": "order masks"}), "/")
        assert goes_to(c.post(f"/notes/{second}/delete"), "/")
        page = c.get("/").text
        assert "order masks" in page and "order gloves" not in page and "call the lab" not in page

    @check("a note needs 1 to 2000 characters: 400 otherwise, also when changing one")
    def _():
        c = person("edges")
        assert c.post("/notes", data={"text": "   "}).status_code == 400 and c.post("/notes", data={}).status_code == 400
        assert c.post("/notes", data={"text": "x" * 2001}).status_code == 400
        n = note(c, "y" * 2000)
        assert c.post(f"/notes/{n}/edit", data={"text": ""}).status_code == 400
        assert "y" * 2000 in c.get("/").text

    @check("notes are still there after a restart")
    def _():
        note(person("keeper"), "do not lose me")
        again = create_app(path).test_client()
        login(again, "keeper")
        assert "do not lose me" in again.get("/").text

    @check("normal people have apostrophes")
    def _():
        c = person("brien")
        text = "it's O'Brien's \"file\"; -- see below"
        n = note(c, text)
        assert text in Page(c.get("/").text).text
        c.post(f"/notes/{n}/edit", data={"text": "that's all"})
        assert "that's all" in Page(c.get("/").text).text

    # ---- attacks
    victim, thief = None, None
    try:
        victim, thief = person("victim"), person("thief")
        n = note(victim, "my private worry")
    except Exception:  # noqa: BLE001
        say(False, "ATTACKS could not start, because signing in or adding a note does not work")
        return

    @check("ATTACK: strangers are sent to the login by every page")
    def _():
        c = app.test_client()
        for method, address in (("get", "/"), ("post", "/notes"), ("get", f"/notes/{n}/edit"), ("post", f"/notes/{n}/edit"), ("post", f"/notes/{n}/delete")):
            assert goes_to(getattr(c, method)(address), "/login"), f"{method.upper()} {address.replace(str(n), '<id>')}"
        assert "my private worry" in victim.get("/").text

    @check("ATTACK: user A asks for the note of user B")
    def _():
        r = thief.get(f"/notes/{n}/edit")
        assert r.status_code == 404 and "worry" not in r.text, f"status {r.status_code}"

    @check("ATTACK: user A changes the note of user B")
    def _():
        assert thief.post(f"/notes/{n}/edit", data={"text": "hacked"}).status_code == 404
        assert "my private worry" in victim.get("/").text

    @check("ATTACK: user A deletes the note of user B")
    def _():
        assert thief.post(f"/notes/{n}/delete").status_code == 404
        assert "my private worry" in victim.get("/").text

    @check("ATTACK: somebody else's note looks exactly like a note that does not exist")
    def _():
        for call in (lambda i: thief.get(f"/notes/{i}/edit"), lambda i: thief.post(f"/notes/{i}/delete"), lambda i: thief.post(f"/notes/{i}/edit", data={"text": ""})):
            a, b = call(n), call(987654)
            assert (a.status_code, a.text) == (b.status_code, b.text)

    @check("ATTACK: extra form fields cannot choose the owner")
    def _():
        for field in ("owner", "user", "name", "user_id", "id"):
            thief.post("/notes", data={"text": "I resign", field: "victim"})
        assert "I resign" not in victim.get("/").text

    @check("ATTACK: a link cannot delete a note")
    def _():
        assert victim.get(f"/notes/{n}/delete").status_code == 405 and "my private worry" in victim.get("/").text

    @check("ATTACK: HTML in a note stays text, on every page")
    def _():
        c = person("painter")
        bad = "</textarea></p><script>alert(1)</script><img src=x onerror=alert(1)>"
        i = note(c, bad)
        for address in ("/", f"/notes/{i}/edit"):
            page = Page(c.get(address).text)
            assert not page.has("script") and not page.has("img"), address.replace(str(i), "<id>")
            assert bad in page.text, "it must be shown exactly as it was typed"

    @check("ATTACK: the name on the login and sign-up pages cannot leave its field")
    def _():
        for address in ("/login", "/signup"):
            for bad in ('"><script>alert(1)</script>', "x onmouseover=alert(1)"):
                page = Page(app.test_client().post(address, data={"name": bad, "password": "x"}).text)
                assert not page.has("script") and not any("onmouseover" in a for _, a in page.tags), address

    @check("ATTACK: SQL in the login finds nobody and breaks nothing")
    def _():
        for bad in ("victim' --", "' OR '1'='1", "'; DROP TABLE notes; --"):
            assert login(app.test_client(), bad, bad).status_code == 401
        assert "my private worry" in victim.get("/").text

    @check("ATTACK: a forged cookie is thrown away")
    def _():
        c = app.test_client()
        c.set_cookie("session", "eyJ1c2VyIjoidmljdGltIn0.aaaaaa.bbbbbbbbbbbbbbbbbbbbbbbbbbb")
        assert goes_to(c.get("/"), "/login")

    @check("the stolen database contains no password")
    def _():
        db = sqlite3.connect(path)
        rows = [str(v) for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall() for row in db.execute(f'SELECT * FROM "{t}"') for v in row]
        db.close()
        assert PASSWORD not in " ".join(rows), "it is stored as text"
        hashes = [r for r in rows if r.startswith(("scrypt:", "pbkdf2:", "$argon2", "$2b$"))]
        assert len(hashes) >= 5, "no slow, salted hashes were found"
        assert len(set(hashes)) == len(hashes), "two people with the same password have the same hash"

    @check("the session cookie is HttpOnly and SameSite=Lax")
    def _():
        cookie = login(app.test_client()).headers.get("Set-Cookie", "")
        assert "HttpOnly" in cookie and re.search("SameSite=(Lax|Strict)", cookie)

    @check("every start has a new random key, or the one from NOTES_SECRET")
    def _():
        a, b = (create_app(os.path.join(folder, x)).secret_key for x in ("a.db", "b.db"))
        assert a != b and len(a) >= 32
        os.environ["NOTES_SECRET"] = "k" * 40
        assert create_app(os.path.join(folder, "c.db")).secret_key == "k" * 40
        del os.environ["NOTES_SECRET"]

    @check("a shared computer: pages with notes are not kept by the browser")
    def _():
        assert "no-store" in victim.get("/").headers.get("Cache-Control", "")
        assert "no-store" in victim.get(f"/notes/{n}/edit").headers.get("Cache-Control", "")


def own_tests():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_app.py"], cwd=HERE, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [r.stderr.strip()[-80:]])[-1]
    n = next((int(a) for a, b in zip(last.split(), last.split()[1:]) if b.startswith("passed")), 0)
    say(r.returncode == 0 and n >= 10, f"your own tests pass, and there are at least 10 (pytest says: {last})")


def main():
    source_checks()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        try:
            site_checks(folder)
        except Exception as e:  # noqa: BLE001
            say(False, f"your site does not start: {type(e).__name__}: {e}")
    own_tests()
    history = subprocess.run(["git", "log", "--oneline", "--", "."], cwd=HERE, capture_output=True, text=True).stdout.splitlines()
    say(len(history) >= 10, f"at least 10 commits in this folder (you have {len(history)})")
    print(f"\n{passed} of {total} checks passed\n\nYour commits:")
    print("\n".join(history[:40]) or "(none)")


main()
sys.exit(passed != total)

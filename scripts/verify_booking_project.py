#!/usr/bin/env python3
"""AI Cybersecurity, module 5 project: the reference must pass self_check.py, and incomplete repairs must be found.

Usage: python scripts/verify_booking_project.py      (needs git, flask and pytest)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-cybersecurity/phase-2-security/cy05-website-weaknesses/project"
A = "app.py"


def swap(old, new, file=A, count=1):
    def change(t):
        text = (t / file).read_text()
        assert old in text, (file, old[:70])
        (t / file).write_text(text.replace(old, new, count))
    return change


def both(*changes):
    return lambda t: [c(t) for c in changes]


def findings(edit):
    def change(t):
        data = json.loads((t / "findings.json").read_text())
        edit(data)
        (t / "findings.json").write_text(json.dumps(data))
    return change


SITE = {   # name: (the incomplete repair, words that must appear in the failed checks)
    "a new page is forgotten": (swap('"forgot", "reset"}', '"forgot", "reset", "show_card"}'), "Rule 1: without signing in"),
    "seeing is protected, changing is not": (both(swap("        my_booking(number)\n        with db():\n            db().execute(\"UPDATE", "        with db():\n            db().execute(\"UPDATE"),
                                                  swap('WHERE id = ? AND house = ?", (request.form["day"], request.form["note"], number, g.user["house"])', 'WHERE id = ?", (request.form["day"], request.form["note"], number)')), "Rule 1: the other house"),
    "403 tells that a booking exists": (swap("or abort(404)", "or (abort(403) if db().execute('SELECT 1 FROM bookings WHERE id = ?', (number,)).fetchone() else abort(404))"), "Rule 1: the other house"),
    "only the button is hidden": (swap('{"delete", "export"}', '{"export"}'), "a nurse cannot delete"),
    "the export has both houses": (swap('FROM bookings WHERE house = ?", (g.user["house"],))', 'FROM bookings")'), "downloads only the own house"),
    "the house comes from the form": (swap('(g.user["house"], f["patient"]', '(f.get("house", g.user["house"]), f["patient"]'), "always belongs"),
    "the form can change the role": (swap("            db().execute(\"UPDATE users SET phone = ?", "            if 'role' in request.form:\n                db().execute('UPDATE users SET role = ? WHERE name = ?', (request.form['role'], g.user['name']))\n            db().execute(\"UPDATE users SET phone = ?"), "Rule 2: people change only"),
    "a website only needs a colon": (swap('parts.scheme in ("http", "https") and parts.netloc != ""', 'parts.scheme != ""'), "Rule 2: a website"),
    "apostrophes are deleted": (swap('q = request.args.get("q", "")', 'q = request.args.get("q", "").replace("\'", "")'), "Rule 3: every name"),
    "% finds everybody": (swap('{plain(q)}', '{q}'), "Rule 3: every name"),
    "the order is still text": (swap('SORTS.get(request.args.get("sort"), SORTS["day"])', '(request.args.get("sort") or "day")'), "Rule 3: an unknown order"),
    "the note is still safe": (swap("{{ b.note }}</p>", "{{ b.note | safe }}</p>"), "Rule 4: what people type"),
    "no quotation marks": (swap('value="{{ q }}"', "value={{ q }}"), "Rule 4: what people type"),
    "old websites are shown": (swap("good_website(me.website) and ", ""), "Rule 4: an old website"),
    "only the name of the file is checked": (swap("data.startswith(beginning)", "f.filename.endswith(k)"), "Rule 5: only PNG"),
    "one byte too much": (swap("len(data) > LARGEST", "len(data) > LARGEST + 1"), "Rule 5: only PNG"),
    "the name comes from the visitor": (both(swap('stored = f"{secrets.token_hex(16)}.{kind}"', "stored = f.filename"), swap('"xb"', '"wb"'), swap('if re.fullmatch(r"[0-9a-f]{32}\\.(png|jpg|pdf)", name) else None', "")), "Rule 5: two files"),
    "colleagues see the card": (swap('(g.user["role"] == "manager" and owner["house"]', '(owner["house"]'), "Rule 5: a card is seen"),
    "every manager sees the card": (swap('g.user["role"] == "manager" and owner["house"] == g.user["house"]', 'g.user["role"] == "manager"'), "Rule 5: a card is seen"),
    "two sentences at the login": (swap('problem="Wrong name or password."', 'problem="Wrong password." if row else "Wrong name."'), "Rule 6: the login does not tell"),
    "only real names have to wait": (swap("                db().execute(\"INSERT INTO wrong_logins", "                if row:\n                    db().execute(\"INSERT INTO wrong_logins"), "Rule 6: after 5 wrong"),
    "the pause never ends": (swap("now - 300)).fetchone()", "0)).fetchone()"), "Rule 6: after 5 wrong"),
    "the limit is in the cookie": (both(swap('if db().execute("SELECT COUNT(*) FROM wrong_logins WHERE name = ? AND at > ?", (name, now - 300)).fetchone()[0] >= 5:', 'if session.get("wrong", 0) >= 5:'),
                                        swap("        if not right or row is None:\n", "        if not right or row is None:\n            session['wrong'] = session.get('wrong', 0) + 1\n")), "Rule 6: after 5 wrong"),
    "two slashes lead away": (swap(' or target.startswith("//")', ""), "Rule 6: after signing in"),
    "forgot tells who works here": (swap('message="If this account exists, we have sent a link.")', 'message="Sent." if app.mails and app.mails[-1][0] == name else "Unknown.")'), "Rule 7: the page"),
    "the token can be read in the database": (swap("return hashlib.sha256(token.encode(errors=\"replace\")).hexdigest()", "return token"), "Rule 7: the link cannot be guessed"),
    "the token is short": (swap("token = secrets.token_urlsafe(32)", "token = secrets.token_hex(4)"), "Rule 7: the link cannot be guessed"),
    "the link works twice": (swap('db().execute("DELETE FROM resets WHERE token_hash = ? AND ends >= ?", (fingerprint(token), now)).rowcount != 1', "False"), "Rule 7: the link works once"),
    "the link never ends": (swap("+ 1800", "+ 10**9"), "Rule 7: the link works once"),
    "fourteen characters": (swap("len(password) < 15", "len(password) < 14"), "Rule 7: a short password"),
    "old visits go on": (swap("version = version + 1", "version = version"), "Rule 7: after the change"),
    "nothing equals nothing": (swap("if not expected or not hmac", "if not hmac"), "Rule 8: a form"),
    "the login form is forgotten": (swap("        if request.method not in (\"GET\"", "        if request.path != '/login' and request.method not in (\"GET\""), "Rule 8: a form"),
    "delete by a link": (both(swap('@app.post("/bookings/<int:number>/delete")', '@app.route("/bookings/<int:number>/delete", methods=["GET", "POST"])')), "Rule 8: nothing is changed by a link"),
    "the error names the table": (swap("Something went wrong.", "Something went wrong: {_problem.original_exception}"), "Rule 9"),
    "the key is still in the code": (swap("or secrets.token_hex(32)", 'or "hope-clinic-2023-hope-clinic-2023"'), "Rule 10: the secret"),
    "headers only when all is well": (swap("    def headers(answer):\n", "    def headers(answer):\n        if answer.status_code != 200:\n            return answer\n"), "Rule 10: cookie"),
}
WORK = {
    "test_works.py was made easier": (swap("assert c.get(link).data == PNG", "assert True", "test_works.py"), "test_works.py is unchanged"),
    "the clinic cannot export": (swap("writerows(tuple(r) for r in", "writerows(tuple(r)[2:3] for r in"), "test_works.py is unchanged"),
    "tests that are never red": (lambda t: (t / "test_security.py").write_text("\n".join(f"def test_{i}():\n    assert True\n" for i in range(14))), "red for the old site"),
    "eleven findings": (findings(lambda d: d.__delitem__(slice(11, None))), "at least 12 findings"),
    "the worst last": (findings(lambda d: d.reverse()), "at least 12 findings"),
    "no siblings": (findings(lambda d: d[3].update(siblings=" ")), "at least 12 findings"),
    "one test for everything": (findings(lambda d: [f.update(test="test_a_nurse_cannot_delete") for f in d]), "at least 12 findings"),
    "whole rules are missing": (findings(lambda d: [f.update(rule=1) for f in d if f["rule"] in (9, 10)]), "9 of the 10 rules"),
    "a door is not on the map": (swap("/cards/<path:name>", "/cards", "REVIEW.md"), "every door"),
    "Mrs. Bello must know SQL": (swap("by changing a form a little", "by SQL injection", "report.md"), "not one technical word"),
    "the database is in Git": (lambda t: (t / "booking.db").write_text("x"), "no database"),
}


def run(change=None, only_rules=False):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for folder in ("files", "reference"):
            for f in (P / folder).iterdir():
                if f.is_file():
                    shutil.copy(f, t)
        if change:
            change(t)
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        env.pop("BOOKING_APP", None)
        if only_rules:
            env["BOOKING_APP"] = "app"
        else:
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
            subprocess.run([*git, "init", "-q"], cwd=t, check=True)
            for i in range(12):
                (t / "diary.txt").write_text(f"{i}")
                subprocess.run([*git, "add", "."], cwd=t, check=True)
                subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=600, env=env)
        failed = [ln[6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
        assert (r.returncode == 0) == (not failed) and "checks passed" in r.stdout, r.stdout + r.stderr
        return failed, r.stdout


def old_site():
    with tempfile.TemporaryDirectory() as tmp:
        for f in (P / "files").iterdir():
            shutil.copy(f, tmp)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=tmp, capture_output=True, text=True, timeout=600, env={**os.environ, "BOOKING_APP": "original", "PYTHONDONTWRITEBYTECODE": "1"})
        works = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_works.py"], cwd=tmp, capture_output=True, text=True, env={**os.environ, "BOOKING_APP": "original"})
        return "\nPASS" not in "\n" + r.stdout and "FAIL" in r.stdout and works.returncode == 0


bad = 0
with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
    reference, old = pool.submit(run), pool.submit(old_site)
    jobs = {name: (pool.submit(run, change, rules), words) for cases, rules in ((SITE, True), (WORK, False)) for name, (change, words) in cases.items()}
    failed, out = reference.result()
    print("ok  reference" if not failed else "BAD reference\n" + out)
    print("ok  the old site works every day and breaks every rule" if old.result() else "BAD the old site")
    bad += bool(failed) + (not old.result())
    for name, (job, words) in jobs.items():
        failed, _ = job.result()
        ok = any(words in f for f in failed)
        bad += not ok
        print(("ok  found: " if ok else "BAD not found: ") + name + ("" if ok else f"  {failed}"))
print(f"\n{len(jobs) + 2} cases, {bad} problems")
sys.exit(bool(bad))

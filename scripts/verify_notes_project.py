#!/usr/bin/env python3
"""AI Cybersecurity, module 3 project: the reference must pass self_check.py, and known weaknesses must be found.

Usage: python scripts/verify_notes_project.py      (needs git, pytest and flask)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-cybersecurity/phase-1-computers-code-web/cy03-python-and-the-web/project"
CASES = {   # name: (file, text, replacement, words that must appear in the failed checks; None: must pass)
    "reference": ("app.py", "", "", None),
    "read another person's note": ("app.py", 'WHERE id = ? AND owner = ?", (note_id, owner)).fetchone()', 'WHERE id = ?", (note_id,)).fetchone()', "asks for the note"),
    "change another person's note": ("app.py", 'text = get_note(db(), session["user"], number)\n        if text is None:\n            abort(404)\n        return render_template("edit.html", number=number, text=text)\n\n    @app.post("/notes/<int:number>/edit")\n    @signed_in_only\n    def edit(number):\n        text = request.form.get("text", "").strip()\n        if get_note(db(), session["user"], number) is None:\n            abort(404)',
                                     'text = get_note(db(), session["user"], number)\n        if text is None:\n            abort(404)\n        return render_template("edit.html", number=number, text=text)\n\n    @app.post("/notes/<int:number>/edit")\n    @signed_in_only\n    def edit(number):\n        text = request.form.get("text", "").strip()\n        with db():\n            db().execute("UPDATE notes SET text = ? WHERE id = ?", (text, number))\n            return redirect("/")', "changes the note"),
    "delete another person's note": ("app.py", 'DELETE FROM notes WHERE id = ? AND owner = ?", (note_id, owner)', 'DELETE FROM notes WHERE id = ?", (note_id,)', "deletes the note"),
    "403 gives away that the note exists": ("app.py", 'if not delete_note(db(), session["user"], number):\n            abort(404)', 'if not delete_note(db(), session["user"], number):\n            abort(403 if db().execute("SELECT 1 FROM notes WHERE id = ?", (number,)).fetchone() else 404)', "looks exactly like"),
    "the form chooses the owner": ("app.py", 'add_note(db(), session["user"], text)', 'add_note(db(), request.form.get("owner", session["user"]), text)', "choose the owner"),
    "one page forgot the login": ("app.py", '    @app.post("/notes/<int:number>/delete")\n    @signed_in_only\n', '    @app.post("/notes/<int:number>/delete")\n', "strangers"),
    "delete with a link": ("app.py", '@app.post("/notes/<int:number>/delete")', '@app.route("/notes/<int:number>/delete", methods=["GET", "POST"])', "a link cannot delete"),
    "protection switched off": ("templates/home.html", "<p>{{ text }}</p>", "<p>{{ text | safe }}</p>", "HTML in a note"),
    "attribute without quotes": ("templates/login.html", 'value="{{ name }}"', "value={{ name }}", "cannot leave its field"),
    "SQL with an f-string": ("app.py", '"SELECT password_hash FROM users WHERE name = ?", (name,)', "f\"SELECT password_hash FROM users WHERE name = '{name}'\"", "SQL"),
    "password as text": ("app.py", "(name, generate_password_hash(password))", "(name, password)", "sign-up and sign-in"),
    "fixed key": ("app.py", 'os.environ.get("NOTES_SECRET") or secrets.token_hex(32)', '"notes"', "secret key"),
    "cookie settings forgotten": ("app.py", 'SESSION_COOKIE_SAMESITE="Lax", ', "", "SameSite"),
    "two messages": ("app.py", 'problem="Wrong name or password."', 'problem="Wrong password." if db().execute("SELECT 1 FROM users WHERE name = ?", (name,)).fetchone() else "Unknown name."', "exactly the same page"),
    "not saved": ("app.py", '    with db:\n        return db.execute("INSERT INTO notes', '    if True:\n        return db.execute("INSERT INTO notes', ""),
    "browser keeps the page": ("app.py", 'answer.headers["Cache-Control"] = "no-store"', "pass", "shared computer"),
    "debug mode": ("app.py", "    return app\n", "    if False:\n        app.run(debug=True)\n    return app\n", "debug mode"),
    "edge of the note length": ("app.py", "1 <= len(text) <= 2000", "1 <= len(text) < 2000", "1 to 2000"),
}


def run(file: str, old: str, new: str, commits: int = 10) -> tuple[list[str], str]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        shutil.copytree(P / "reference", t, dirs_exist_ok=True)
        shutil.copy(P / "files/self_check.py", t)
        for name, text in (("README.md", "x"), ("SECURITY.md", "x"), (".gitignore", "*.db\n.venv/\n")):
            (t / name).write_text(text)
        if old:
            source = (t / file).read_text()
            assert source.count(old) == 1, (file, old[:60], source.count(old))
            (t / file).write_text(source.replace(old, new))
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], cwd=t, check=True)
        for i in range(commits):
            (t / "README.md").write_text(f"x{i}")
            subprocess.run([*git, "add", "README.md"], cwd=t, check=True)
            subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=400)
        failed = [ln[6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
        assert (r.returncode == 0) == (not failed), r.stdout + r.stderr
        return failed, r.stdout + r.stderr


bad = 0
for name, (file, old, new, want) in CASES.items():
    failed, out = run(file, old, new)
    ok = not failed if want is None else bool(failed) and any(want in f for f in failed)
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name}: {[f[:70] for f in failed]}" + ("" if ok else "\n" + out))
failed, _ = run("app.py", "", "", commits=3)
ok = len(failed) == 1 and "10 commits" in failed[0]
bad += not ok
print(("ok  " if ok else "BAD ") + f"three commits only: {failed}")
sys.exit(bool(bad))

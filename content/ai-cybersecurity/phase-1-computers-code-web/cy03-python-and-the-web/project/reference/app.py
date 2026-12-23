"""Ward Notes: private notes for clinic staff. Start it with: flask run"""
import os
import secrets
import sqlite3
import string
from functools import wraps

from flask import Flask, abort, g, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (name TEXT PRIMARY KEY, password_hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, owner TEXT NOT NULL REFERENCES users (name), text TEXT NOT NULL);
"""
ALLOWED = string.ascii_lowercase + string.digits
NOBODY = generate_password_hash("no account has this password")


# ---- accounts
def sign_up(db, name, password):
    """Creates an account. Returns None, or a text with the first problem."""
    if not 3 <= len(name) <= 20 or not all(c in ALLOWED for c in name):
        return "Choose a name of 3 to 20 small letters and digits."
    if len(password) < 15:
        return "Use at least 15 characters. A short sentence is easy to remember."
    try:
        with db:
            db.execute("INSERT INTO users (name, password_hash) VALUES (?, ?)", (name, generate_password_hash(password)))
    except sqlite3.IntegrityError:
        return "That name is taken."
    return None


def password_ok(db, name, password):
    row = db.execute("SELECT password_hash FROM users WHERE name = ?", (name,)).fetchone()
    right = check_password_hash(row[0] if row else NOBODY, password)      # the same work for unknown names
    return right and row is not None


# ---- notes: the owner is part of every question
def add_note(db, owner, text):
    with db:
        return db.execute("INSERT INTO notes (owner, text) VALUES (?, ?)", (owner, text)).lastrowid


def list_notes(db, owner):
    return db.execute("SELECT id, text FROM notes WHERE owner = ? ORDER BY id DESC", (owner,)).fetchall()


def get_note(db, owner, note_id):
    row = db.execute("SELECT text FROM notes WHERE id = ? AND owner = ?", (note_id, owner)).fetchone()
    return row[0] if row else None


def change_note(db, owner, note_id, text):
    with db:
        return db.execute("UPDATE notes SET text = ? WHERE id = ? AND owner = ?", (text, note_id, owner)).rowcount == 1


def delete_note(db, owner, note_id):
    with db:
        return db.execute("DELETE FROM notes WHERE id = ? AND owner = ?", (note_id, owner)).rowcount == 1


def note_problem(text):
    return None if 1 <= len(text) <= 2000 else "A note needs 1 to 2000 characters."


# ---- the site
def signed_in_only(page):
    @wraps(page)
    def checked(*args, **kwargs):
        if "user" not in session:
            return redirect("/login")
        return page(*args, **kwargs)
    return checked


def create_app(database="notes.db"):
    app = Flask(__name__)
    app.secret_key = os.environ.get("NOTES_SECRET") or secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=100_000)
    with sqlite3.connect(database) as first:
        first.executescript(SCHEMA)
    first.close()

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(database)
        return g.db

    @app.teardown_appcontext
    def close(_error):
        if "db" in g:
            g.db.close()

    @app.after_request
    def keep_nothing(answer):
        answer.headers["Cache-Control"] = "no-store"        # shared computers: the Back button must not show notes after sign-out
        return answer

    @app.get("/signup")
    def signup_form():
        return render_template("signup.html")

    @app.post("/signup")
    def signup():
        name = request.form.get("name", "").strip()
        problem = sign_up(db(), name, request.form.get("password", ""))
        if problem:
            return render_template("signup.html", problem=problem, name=name), 400
        return redirect("/login")

    @app.get("/login")
    def login_form():
        return render_template("login.html")

    @app.post("/login")
    def login():
        name = request.form.get("name", "").strip()
        if not password_ok(db(), name, request.form.get("password", "")):
            return render_template("login.html", problem="Wrong name or password.", name=name), 401
        session.clear()
        session["user"] = name
        return redirect("/")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect("/login")

    @app.get("/")
    @signed_in_only
    def home():
        return render_template("home.html", user=session["user"], notes=list_notes(db(), session["user"]))

    @app.post("/notes")
    @signed_in_only
    def add():
        text = request.form.get("text", "").strip()
        if problem := note_problem(text):
            notes = list_notes(db(), session["user"])
            return render_template("home.html", user=session["user"], notes=notes, problem=problem, text=text), 400
        add_note(db(), session["user"], text)
        return redirect("/")

    @app.get("/notes/<int:number>/edit")
    @signed_in_only
    def edit_form(number):
        text = get_note(db(), session["user"], number)
        if text is None:
            abort(404)
        return render_template("edit.html", number=number, text=text)

    @app.post("/notes/<int:number>/edit")
    @signed_in_only
    def edit(number):
        text = request.form.get("text", "").strip()
        if get_note(db(), session["user"], number) is None:
            abort(404)
        if problem := note_problem(text):
            return render_template("edit.html", number=number, text=text, problem=problem), 400
        change_note(db(), session["user"], number, text)
        return redirect("/")

    @app.post("/notes/<int:number>/delete")
    @signed_in_only
    def delete(number):
        if not delete_note(db(), session["user"], number):
            abort(404)
        return redirect("/")

    return app

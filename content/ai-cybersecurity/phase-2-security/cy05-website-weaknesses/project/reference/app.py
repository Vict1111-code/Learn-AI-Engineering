"""Hope Clinic: bookings, after the review. Start it with: flask run"""
import csv
import hashlib
import hmac
import io
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, abort, g, redirect, render_template, request, send_file, session
from jinja2 import DictLoader
from werkzeug.security import check_password_hash, generate_password_hash

DEMO_PASSWORD = "four tired goats sing"          # for the made-up people below
SCHEMA = """
CREATE TABLE users (name TEXT PRIMARY KEY, password_hash TEXT NOT NULL, role TEXT NOT NULL, house TEXT NOT NULL,
                    phone TEXT NOT NULL DEFAULT '', website TEXT NOT NULL DEFAULT '', card TEXT NOT NULL DEFAULT '', version INTEGER NOT NULL DEFAULT 1);
CREATE TABLE bookings (id INTEGER PRIMARY KEY, house TEXT NOT NULL, patient TEXT NOT NULL, day TEXT NOT NULL, note TEXT NOT NULL);
CREATE TABLE resets (name TEXT PRIMARY KEY, token_hash TEXT NOT NULL, ends INTEGER NOT NULL);
CREATE TABLE wrong_logins (name TEXT NOT NULL, at INTEGER NOT NULL);
"""
PEOPLE = [("ngozi", "nurse", "north"), ("chuka", "nurse", "north"), ("bello", "manager", "north"), ("amina", "nurse", "south"), ("musa", "manager", "south")]
BOOKINGS = [("north", "Ada Obi", "2027-01-11", "first visit"), ("north", "Mr. Okoro", "2027-01-12", "is afraid of needles"),
            ("south", "Bola Ade", "2027-01-11", "result of the test"), ("south", "Zainab Musa", "2027-01-13", "please call first")]

PAGES = {
    "base.html": """<!doctype html><html lang="en"><meta charset="utf-8"><title>Hope Clinic</title><h1>Hope Clinic</h1>
{% if user %}<p>{{ user.name }} ({{ user.role }}, {{ user.house }}) <a href="/">Bookings</a> <a href="/me">My page</a></p>
<form method="post" action="/logout"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><button>Sign out</button></form>{% endif %}
{% if problem %}<p role="alert">{{ problem }}</p>{% endif %}{% block content %}{% endblock %}</html>""",
    "login.html": """{% extends "base.html" %}{% block content %}<form method="post"><input type="hidden" name="csrf" value="{{ csrf_token() }}">
<label>Name <input name="name" value="{{ name }}"></label> <label>Password <input name="password" type="password"></label>
<input type="hidden" name="next" value="{{ next }}"><button>Sign in</button></form><p><a href="/forgot">Forgot your password?</a></p>{% endblock %}""",
    "home.html": """{% extends "base.html" %}{% block content %}
<form><input name="q" value="{{ q }}"><select name="sort"><option>day</option><option>patient</option></select><button>Search</button></form>
{% for b in bookings %}<article><h2><a href="/bookings/{{ b.id }}">{{ b.patient }}</a></h2><p>{{ b.day }}: {{ b.note }}</p></article>
{% else %}<p>No bookings.</p>{% endfor %}
<form method="post" action="/bookings"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><input name="patient"><input name="day"><input name="note"><button>New booking</button></form>{% endblock %}""",
    "booking.html": """{% extends "base.html" %}{% block content %}<h2>{{ b.patient }}</h2>
<form method="post" action="/bookings/{{ b.id }}/change"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><input name="day" value="{{ b.day }}"><textarea name="note">{{ b.note }}</textarea><button>Save</button></form>
{% if user.role == "manager" %}<form method="post" action="/bookings/{{ b.id }}/delete"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><button>Delete</button></form>{% endif %}{% endblock %}""",
    "me.html": """{% extends "base.html" %}{% block content %}<form method="post" action="/me"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><label>Phone <input name="phone" value="{{ me.phone }}"></label>
<label>Website <input name="website" value="{{ me.website }}"></label><button>Save</button></form>
{% if good_website(me.website) and me.website %}<p><a href="{{ me.website }}">{{ me.website }}</a></p>{% endif %}
<form method="post" action="/me/card" enctype="multipart/form-data"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><input type="file" name="card"><button>Send my insurance card</button></form>
{% if me.card %}<p><a href="/cards/{{ me.card }}">My card</a></p>{% endif %}{% endblock %}""",
    "forgot.html": """{% extends "base.html" %}{% block content %}<p>{{ message }}</p><form method="post"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><label>Name <input name="name"></label><button>Send me a link</button></form>{% endblock %}""",
    "reset.html": """{% extends "base.html" %}{% block content %}<form method="post"><input type="hidden" name="csrf" value="{{ csrf_token() }}"><input type="hidden" name="token" value="{{ token }}">
<label>New password <input name="password" type="password"></label><button>Save</button></form>{% endblock %}""",
}

SORTS = {"day": "day, id", "patient": "patient COLLATE NOCASE, id"}
NEEDS_MANAGER = {"delete", "export"}
OPEN_PAGES = {"login_form", "login", "forgot", "reset"}
KINDS = {"png": bytes.fromhex("89504e470d0a1a0a"), "jpg": bytes.fromhex("ffd8ff"), "pdf": b"%PDF-"}
LARGEST = 2_000_000
NOBODY = generate_password_hash("no account has this password")


def plain(words):
    return words.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def good_website(text):
    if not text:
        return True
    try:
        parts = urlsplit(text)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and parts.netloc != ""


def safe_next(target):
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target or not target.isprintable():
        return "/"
    return target


def fingerprint(token):
    return hashlib.sha256(token.encode(errors="replace")).hexdigest()


def create_app(database="booking.db", uploads="uploads", clock=time.time):
    app = Flask(__name__)
    app.jinja_loader = DictLoader(PAGES)
    app.secret_key = os.environ.get("BOOKING_SECRET") or secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=LARGEST + 100_000)
    app.jinja_env.globals.update(csrf_token=lambda: session.setdefault("csrf", secrets.token_urlsafe(32)), good_website=good_website)
    app.clock = clock
    app.mails = []                                # instead of real emails: (name, link)
    uploads = Path(uploads)
    uploads.mkdir(exist_ok=True)
    if not Path(database).exists():
        first = sqlite3.connect(database)
        first.executescript(SCHEMA)
        password_hash = generate_password_hash(DEMO_PASSWORD)
        first.executemany("INSERT INTO users (name, password_hash, role, house) VALUES (?, ?, ?, ?)", [(n, password_hash, r, h) for n, r, h in PEOPLE])
        first.executemany("INSERT INTO bookings (house, patient, day, note) VALUES (?, ?, ?, ?)", BOOKINGS)
        first.commit()
        first.close()

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(database)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close(_problem):
        if "db" in g:
            g.db.close()

    def current():
        """The person who is signed in, or None."""
        return db().execute("SELECT * FROM users WHERE name = ? AND version = ?", (session.get("name"), session.get("version"))).fetchone()

    @app.before_request
    def closed_by_default():
        """Every request comes through here, so no page can forget it."""
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            sent, expected = request.form.get("csrf") or "", session.get("csrf") or ""
            if not expected or not hmac.compare_digest(sent.encode(errors="replace"), expected.encode()):
                abort(400)
        if request.endpoint is None or request.endpoint in OPEN_PAGES:
            return None
        g.user = current()
        if not g.user:
            session.pop("name", None)
            return redirect("/login?next=" + (request.path if request.method == "GET" else "/"))
        if request.endpoint in NEEDS_MANAGER and g.user["role"] != "manager":
            if request.endpoint == "delete":
                my_booking(request.view_args["number"])         # the other house does not exist, also for the answer 403
            abort(403)
        return None

    @app.after_request
    def headers(answer):
        answer.headers["Content-Security-Policy"] = "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
        answer.headers["X-Content-Type-Options"] = "nosniff"
        answer.headers["Referrer-Policy"] = "same-origin"
        return answer

    def my_booking(number):
        """The booking, if it belongs to the house of whoever is signed in. Otherwise it does not exist."""
        return db().execute("SELECT * FROM bookings WHERE id = ? AND house = ?", (number, g.user["house"])).fetchone() or abort(404)

    def show(page, status=200, **values):
        return render_template(page, user=current(), **values), status

    @app.errorhandler(500)
    def broken(_problem):
        number = secrets.token_hex(3)
        app.logger.error("The number that the visitor saw: %s", number)          # Flask has already written the details into the log
        return f"<h1>Hope Clinic</h1><p>Something went wrong. If you call us, please say {number}.</p>", 500

    # ---- signing in
    @app.get("/login")
    def login_form():
        return show("login.html", next=safe_next(request.args.get("next")))

    @app.post("/login")
    def login():
        name, target = request.form.get("name", ""), safe_next(request.form.get("next"))
        now = int(clock())
        if db().execute("SELECT COUNT(*) FROM wrong_logins WHERE name = ? AND at > ?", (name, now - 300)).fetchone()[0] >= 5:
            return show("login.html", 429, problem="Too many attempts. Please wait five minutes.", name=name, next=target)
        row = db().execute("SELECT * FROM users WHERE name = ?", (name,)).fetchone()
        right = check_password_hash(row["password_hash"] if row else NOBODY, request.form.get("password", ""))      # the same work for unknown names
        if not right or row is None:
            with db():
                db().execute("DELETE FROM wrong_logins WHERE at <= ?", (now - 300,))
                db().execute("INSERT INTO wrong_logins VALUES (?, ?)", (name, now))
            return show("login.html", 401, problem="Wrong name or password.", name=name, next=target)
        session.clear()
        session.update(name=name, version=row["version"])
        return redirect(target)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect("/login")

    @app.route("/forgot", methods=["GET", "POST"])
    def forgot():
        if request.method == "GET":
            return show("forgot.html")
        name = request.form.get("name", "")
        if db().execute("SELECT 1 FROM users WHERE name = ?", (name,)).fetchone():
            token = secrets.token_urlsafe(32)
            with db():
                db().execute("INSERT OR REPLACE INTO resets VALUES (?, ?, ?)", (name, fingerprint(token), int(clock()) + 1800))
            app.mails.append((name, f"/reset?token={token}"))
        return show("forgot.html", message="If this account exists, we have sent a link.")

    @app.route("/reset", methods=["GET", "POST"])
    def reset():
        if request.method == "GET":
            return show("reset.html", token=request.args.get("token", ""))
        token, password, now = request.form.get("token", ""), request.form.get("password", ""), int(clock())
        row = db().execute("SELECT name FROM resets WHERE token_hash = ? AND ends >= ?", (fingerprint(token), now)).fetchone()
        if row is None:
            return show("reset.html", 400, problem="This link is not valid any more. Please ask for a new one.")
        if len(password) < 15:
            return show("reset.html", 400, problem="Use at least 15 characters. A short sentence is easy to remember.", token=token)
        password_hash = generate_password_hash(password)
        with db():
            if db().execute("DELETE FROM resets WHERE token_hash = ? AND ends >= ?", (fingerprint(token), now)).rowcount != 1:
                abort(400)                                       # somebody used it in the same second
            db().execute("UPDATE users SET password_hash = ?, version = version + 1 WHERE name = ?", (password_hash, row["name"]))
        return redirect("/login")

    # ---- bookings
    @app.get("/")
    def home():
        q = request.args.get("q", "")
        order_by = SORTS.get(request.args.get("sort"), SORTS["day"])        # our own text, never the visitor's
        rows = db().execute(rf"SELECT * FROM bookings WHERE house = ? AND patient LIKE ? ESCAPE '\' ORDER BY {order_by}", (g.user["house"], f"%{plain(q)}%")).fetchall()
        return show("home.html", bookings=rows, q=q)

    @app.post("/bookings")
    def add():
        f = request.form
        with db():
            db().execute("INSERT INTO bookings (house, patient, day, note) VALUES (?, ?, ?, ?)", (g.user["house"], f["patient"], f["day"], f["note"]))
        return redirect("/")

    @app.get("/bookings/<int:number>")
    def booking(number):
        return show("booking.html", b=my_booking(number))

    @app.post("/bookings/<int:number>/change")
    def change(number):
        my_booking(number)
        with db():
            db().execute("UPDATE bookings SET day = ?, note = ? WHERE id = ? AND house = ?", (request.form["day"], request.form["note"], number, g.user["house"]))
        return redirect("/")

    @app.post("/bookings/<int:number>/delete")
    def delete(number):
        my_booking(number)
        with db():
            db().execute("DELETE FROM bookings WHERE id = ? AND house = ?", (number, g.user["house"]))
        return redirect("/")

    @app.get("/export")
    def export():
        out = io.StringIO()
        csv.writer(out).writerows(tuple(r) for r in db().execute("SELECT id, house, patient, day, note FROM bookings WHERE house = ?", (g.user["house"],)))
        return out.getvalue(), {"Content-Type": "text/csv; charset=utf-8"}

    # ---- my page
    @app.route("/me", methods=["GET", "POST"])
    def me():
        if request.method == "GET":
            return show("me.html", me=g.user)
        phone, website = request.form.get("phone", ""), request.form.get("website", "").strip()
        if not good_website(website):
            return show("me.html", 400, me=g.user, problem="A website begins with http:// or https://")
        with db():
            db().execute("UPDATE users SET phone = ?, website = ? WHERE name = ?", (phone, website, g.user["name"]))
        return redirect("/me")

    @app.post("/me/card")
    def card():
        f = request.files.get("card")
        data = f.read(LARGEST + 1) if f else b""
        kind = next((k for k, beginning in KINDS.items() if data.startswith(beginning)), None)
        if kind is None or len(data) > LARGEST:
            return show("me.html", 400, me=g.user, problem="Please send a PNG, a JPEG or a PDF of at most 2 MB.")
        stored = f"{secrets.token_hex(16)}.{kind}"
        with open(uploads / stored, "xb") as file:
            file.write(data)
        with db():
            db().execute("UPDATE users SET card = ? WHERE name = ?", (stored, g.user["name"]))
        return redirect("/me")

    @app.get("/cards/<name>")
    def show_card(name):
        owner = db().execute("SELECT name, house FROM users WHERE card = ?", (name,)).fetchone() if re.fullmatch(r"[0-9a-f]{32}\.(png|jpg|pdf)", name) else None
        if owner is None or not (owner["name"] == g.user["name"] or (g.user["role"] == "manager" and owner["house"] == g.user["house"])):
            abort(404)
        return send_file((uploads / name).resolve())

    return app


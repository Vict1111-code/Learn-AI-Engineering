"""Hope Clinic: bookings. Made by a company that does not exist any more.

THIS SITE HAS WEAKNESSES ON PURPOSE. It is for a review on your own computer. Never put it on the internet.

    flask --app original run
"""
import csv
import hashlib
import io
import sqlite3
import time
import traceback
from pathlib import Path

from flask import Flask, abort, g, redirect, render_template, request, send_file, session
from jinja2 import DictLoader
from werkzeug.security import check_password_hash, generate_password_hash

DEMO_PASSWORD = "four tired goats sing"          # for the made-up people below
SCHEMA = """
CREATE TABLE users (name TEXT PRIMARY KEY, password_hash TEXT NOT NULL, role TEXT NOT NULL, house TEXT NOT NULL,
                    phone TEXT NOT NULL DEFAULT '', website TEXT NOT NULL DEFAULT '', card TEXT NOT NULL DEFAULT '');
CREATE TABLE bookings (id INTEGER PRIMARY KEY, house TEXT NOT NULL, patient TEXT NOT NULL, day TEXT NOT NULL, note TEXT NOT NULL);
CREATE TABLE resets (name TEXT, token TEXT);
"""
PEOPLE = [("ngozi", "nurse", "north"), ("chuka", "nurse", "north"), ("bello", "manager", "north"), ("amina", "nurse", "south"), ("musa", "manager", "south")]
BOOKINGS = [("north", "Ada Obi", "2027-01-11", "first visit"), ("north", "Mr. Okoro", "2027-01-12", "is afraid of needles"),
            ("south", "Bola Ade", "2027-01-11", "result of the test"), ("south", "Zainab Musa", "2027-01-13", "please call first")]

PAGES = {
    "base.html": """<!doctype html><html lang="en"><meta charset="utf-8"><title>Hope Clinic</title><h1>Hope Clinic</h1>
{% if user %}<p>{{ user.name }} ({{ user.role }}, {{ user.house }}) <a href="/">Bookings</a> <a href="/me">My page</a></p>
<form method="post" action="/logout"><button>Sign out</button></form>{% endif %}
{% if problem %}<p role="alert">{{ problem }}</p>{% endif %}{% block content %}{% endblock %}</html>""",
    "login.html": """{% extends "base.html" %}{% block content %}<form method="post">
<label>Name <input name="name" value="{{ name }}"></label> <label>Password <input name="password" type="password"></label>
<input type="hidden" name="next" value="{{ next }}"><button>Sign in</button></form><p><a href="/forgot">Forgot your password?</a></p>{% endblock %}""",
    "home.html": """{% extends "base.html" %}{% block content %}
<form><input name="q" value={{ q }}><select name="sort"><option>day</option><option>patient</option></select><button>Search</button></form>
{% for b in bookings %}<article><h2><a href="/bookings/{{ b.id }}">{{ b.patient }}</a></h2><p>{{ b.day }}: {{ b.note | safe }}</p></article>
{% else %}<p>No bookings.</p>{% endfor %}
<form method="post" action="/bookings"><input name="patient"><input name="day"><input name="note"><button>New booking</button></form>{% endblock %}""",
    "booking.html": """{% extends "base.html" %}{% block content %}<h2>{{ b.patient }}</h2>
<form method="post" action="/bookings/{{ b.id }}/change"><input name="day" value="{{ b.day }}"><textarea name="note">{{ b.note }}</textarea><button>Save</button></form>
{% if user.role == "manager" %}<a href="/bookings/{{ b.id }}/delete">Delete</a>{% endif %}{% endblock %}""",
    "me.html": """{% extends "base.html" %}{% block content %}<form method="post" action="/me"><label>Phone <input name="phone" value="{{ me.phone }}"></label>
<label>Website <input name="website" value="{{ me.website }}"></label><button>Save</button></form>
{% if me.website %}<p><a href="{{ me.website }}">{{ me.website }}</a></p>{% endif %}
<form method="post" action="/me/card" enctype="multipart/form-data"><input type="file" name="card"><button>Send my insurance card</button></form>
{% if me.card %}<p><a href="/cards/{{ me.card }}">My card</a></p>{% endif %}{% endblock %}""",
    "forgot.html": """{% extends "base.html" %}{% block content %}<p>{{ message }}</p><form method="post"><label>Name <input name="name"></label><button>Send me a link</button></form>{% endblock %}""",
    "reset.html": """{% extends "base.html" %}{% block content %}<form method="post"><input type="hidden" name="token" value="{{ token }}">
<label>New password <input name="password" type="password"></label><button>Save</button></form>{% endblock %}""",
}


def create_app(database="booking.db", uploads="uploads", clock=time.time):
    app = Flask(__name__)
    app.jinja_loader = DictLoader(PAGES)
    app.secret_key = "hope-clinic-2023"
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
        return db().execute("SELECT * FROM users WHERE name = ?", (session.get("name"),)).fetchone()

    def show(page, status=200, **values):
        return render_template(page, user=current(), **values), status

    @app.errorhandler(500)
    def broken(_problem):
        return "<h1>Error</h1><pre>" + traceback.format_exc() + "</pre>", 500

    # ---- signing in
    @app.get("/login")
    def login_form():
        return show("login.html", next=request.args.get("next", "/"))

    @app.post("/login")
    def login():
        name, target = request.form.get("name", ""), request.form.get("next") or "/"
        row = db().execute("SELECT * FROM users WHERE name = ?", (name,)).fetchone()
        if row is None:
            return show("login.html", 401, problem="There is no user with this name.", name=name, next=target)
        if not check_password_hash(row["password_hash"], request.form.get("password", "")):
            return show("login.html", 401, problem="The password is wrong.", name=name, next=target)
        session["name"] = name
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
        if db().execute("SELECT 1 FROM users WHERE name = ?", (name,)).fetchone() is None:
            return show("forgot.html", 404, message="We do not know this name.")
        token = hashlib.md5(name.encode()).hexdigest()
        with db():
            db().execute("INSERT INTO resets VALUES (?, ?)", (name, token))
        app.mails.append((name, f"/reset?token={token}"))
        return show("forgot.html", message="We have sent a link.")

    @app.route("/reset", methods=["GET", "POST"])
    def reset():
        if request.method == "GET":
            return show("reset.html", token=request.args.get("token", ""))
        row = db().execute("SELECT name FROM resets WHERE token = ?", (request.form.get("token", ""),)).fetchone()
        if row is None:
            return show("reset.html", 400, problem="This link is not valid.")
        with db():
            db().execute("UPDATE users SET password_hash = ? WHERE name = ?", (generate_password_hash(request.form.get("password", "")), row["name"]))
        return redirect("/login")

    # ---- bookings
    @app.get("/")
    def home():
        user = current()
        if not user:
            return redirect("/login?next=/")
        q, sort = request.args.get("q", ""), request.args.get("sort", "day")
        rows = db().execute(f"SELECT * FROM bookings WHERE house = '{user['house']}' AND patient LIKE '%{q}%' ORDER BY {sort}").fetchall()
        return show("home.html", bookings=rows, q=q)

    @app.post("/bookings")
    def add():
        user = current()
        if not user:
            return redirect("/login?next=/")
        f = request.form
        with db():
            db().execute("INSERT INTO bookings (house, patient, day, note) VALUES (?, ?, ?, ?)", (f.get("house", user["house"]), f["patient"], f["day"], f["note"]))
        return redirect("/")

    @app.get("/bookings/<int:number>")
    def booking(number):
        if not current():
            return redirect("/login?next=/")
        b = db().execute("SELECT * FROM bookings WHERE id = ?", (number,)).fetchone()
        return show("booking.html", b=b) if b else abort(404)

    @app.post("/bookings/<int:number>/change")
    def change(number):
        if not current():
            return redirect("/login?next=/")
        with db():
            db().execute("UPDATE bookings SET day = ?, note = ? WHERE id = ?", (request.form["day"], request.form["note"], number))
        return redirect("/")

    @app.route("/bookings/<int:number>/delete", methods=["GET", "POST"])
    def delete(number):
        if not current():
            return redirect("/login?next=/")
        with db():
            db().execute("DELETE FROM bookings WHERE id = ?", (number,))
        return redirect("/")

    @app.get("/export")
    def export():
        out = io.StringIO()
        csv.writer(out).writerows(tuple(r) for r in db().execute("SELECT id, house, patient, day, note FROM bookings"))
        return out.getvalue(), {"Content-Type": "text/csv; charset=utf-8"}

    # ---- my page
    @app.route("/me", methods=["GET", "POST"])
    def me():
        user = current()
        if not user:
            return redirect("/login?next=/me")
        if request.method == "GET":
            return show("me.html", me=user)
        with db():
            for field, value in request.form.items():
                db().execute(f"UPDATE users SET {field} = ? WHERE name = ?", (value, user["name"]))
        return redirect("/me")

    @app.post("/me/card")
    def card():
        user = current()
        if not user:
            return redirect("/login?next=/me")
        f = request.files["card"]
        f.save(uploads / f.filename)
        with db():
            db().execute("UPDATE users SET card = ? WHERE name = ?", (f.filename, user["name"]))
        return redirect("/me")

    @app.get("/cards/<path:name>")
    def show_card(name):
        return send_file((uploads / name).resolve())

    return app


if __name__ == "__main__":
    create_app().run(debug=True)

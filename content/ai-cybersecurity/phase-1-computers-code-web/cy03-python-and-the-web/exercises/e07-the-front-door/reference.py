import os
import secrets

from flask import Flask, redirect, render_template_string, request, session

LOGIN = """
<h1>Sign in</h1>
{% if problem %}<p role="alert">{{ problem }}</p>{% endif %}
<form method="post">
  <label>Name <input name="name" value="{{ name }}" autocomplete="username"></label>
  <label>Password <input name="password" type="password" autocomplete="current-password"></label>
  <button>Sign in</button>
</form>
"""
HOME = """
<p>Signed in as {{ user }}</p>
<form method="post" action="/logout"><button>Sign out</button></form>
"""


def create_app(password_ok):
    app = Flask(__name__)
    app.secret_key = os.environ.get("NOTES_SECRET") or secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

    @app.get("/login")
    def login_form():
        return render_template_string(LOGIN, name="", problem="")

    @app.post("/login")
    def login():
        name = request.form.get("name", "")
        if not password_ok(name, request.form.get("password", "")):
            return render_template_string(LOGIN, name=name, problem="Wrong name or password."), 401
        session.clear()
        session["user"] = name
        return redirect("/")

    @app.get("/")
    def home():
        if "user" not in session:
            return redirect("/login")
        return render_template_string(HOME, user=session["user"])

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect("/login")

    return app

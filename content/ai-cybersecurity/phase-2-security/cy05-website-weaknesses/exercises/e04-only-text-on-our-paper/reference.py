import secrets
from urllib.parse import urlsplit

from flask import Flask, g, render_template_string, request

PERSON = """<h1>{{ name }}</h1>
<p>{{ motto }}</p>
<p>{% if linked %}<a href="{{ website }}" rel="noopener">{{ website }}</a>{% else %}{{ website }}{% endif %}</p>
<script nonce="{{ nonce }}">const person = {{ {"name": name, "motto": motto} | tojson }};</script>"""
NOBODY = "<p>There is nobody called {{ name }}.</p>"
FIND = """<form><input name="q" value="{{ q }}"></form>
<ul>{% for name in names %}<li>{{ name }}</li>{% endfor %}</ul>"""


def good_link(text):
    try:
        parts = urlsplit(text)
    except ValueError:                                  # for example "http://[broken"
        return False
    return parts.scheme in ("http", "https") and parts.netloc != ""


def create_app(people):
    """people: {"ngozi": {"motto": "...", "website": "..."}}"""
    app = Flask(__name__)

    @app.before_request
    def new_nonce():
        g.nonce = secrets.token_urlsafe(16)

    @app.after_request
    def policy(answer):
        answer.headers["Content-Security-Policy"] = (
            f"default-src 'self'; script-src 'self' 'nonce-{g.nonce}'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        return answer

    @app.get("/p/<name>")
    def person(name):
        if name not in people:
            return render_template_string(NOBODY, name=name), 404
        p = people[name]
        return render_template_string(PERSON, name=name, motto=p["motto"], website=p["website"], linked=good_link(p["website"]), nonce=g.nonce)

    @app.get("/find")
    def find():
        q = request.args.get("q", "")
        return render_template_string(FIND, q=q, names=[name for name in people if q in name])

    return app

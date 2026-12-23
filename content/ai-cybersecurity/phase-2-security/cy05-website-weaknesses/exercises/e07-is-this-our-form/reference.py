import hmac
import secrets

from flask import abort, request, session


def csrf_token():
    return session.setdefault("csrf", secrets.token_urlsafe(32))


def protect(app):
    """Refuses every change that does not come from one of our own forms."""
    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def is_this_our_form():
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return
        sent = request.form.get("csrf") or request.headers.get("X-CSRF-Token") or ""
        expected = session.get("csrf") or ""
        if not expected or not hmac.compare_digest(sent.encode(errors="replace"), expected.encode()):
            abort(400)


def safe_next(target):
    """Where to go after the login. Only to our own pages."""
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target or not target.isprintable():
        return "/"
    return target

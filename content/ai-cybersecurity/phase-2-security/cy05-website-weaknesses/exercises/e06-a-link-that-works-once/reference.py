import hashlib
import secrets

from werkzeug.security import generate_password_hash

MINUTES = 30


def fingerprint(token):
    return hashlib.sha256(token.encode(errors="replace")).hexdigest()


def start(db, name, now):
    """A secret for the link in the email, or None if there is no such user."""
    if db.execute("SELECT 1 FROM users WHERE name = ?", (name,)).fetchone() is None:
        return None
    token = secrets.token_urlsafe(32)
    with db:
        db.execute("INSERT OR REPLACE INTO resets (name, token_hash, ends) VALUES (?, ?, ?)", (name, fingerprint(token), now + MINUTES * 60))
    return token


def finish(db, token, new_password, now):
    """Sets the new password, if the link is good. Then the link is used up."""
    row = db.execute("SELECT name FROM resets WHERE token_hash = ? AND ends >= ?", (fingerprint(token), now)).fetchone()
    if row is None:
        return False
    if len(new_password) < 15:
        raise ValueError("Use at least 15 characters. A short sentence is easy to remember.")
    password_hash = generate_password_hash(new_password)            # slow, so before we touch the database
    with db:
        used = db.execute("DELETE FROM resets WHERE token_hash = ? AND ends >= ?", (fingerprint(token), now))
        if used.rowcount != 1:                                      # somebody was faster
            return False
        db.execute("UPDATE users SET password_hash = ?, version = version + 1 WHERE name = ?", (password_hash, row[0]))
    return True

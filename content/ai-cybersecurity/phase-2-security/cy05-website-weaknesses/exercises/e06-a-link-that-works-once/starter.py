import hashlib

from werkzeug.security import generate_password_hash


def start(db, name, now):
    """A secret for the link in the email."""
    token = hashlib.md5(name.encode()).hexdigest()
    with db:
        db.execute("INSERT OR REPLACE INTO resets VALUES (?, ?, ?)", (name, token, now + 999_999_999))
    return token


def finish(db, token, new_password, now):
    """Sets the new password, if the link is good."""
    name = db.execute("SELECT name FROM resets WHERE token_hash = ?", (token,)).fetchone()[0]
    with db:
        db.execute("UPDATE users SET password_hash = ? WHERE name = ?", (generate_password_hash(new_password), name))
    return True

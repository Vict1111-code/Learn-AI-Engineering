import sqlite3
import string

from werkzeug.security import check_password_hash, generate_password_hash

ALLOWED = string.ascii_lowercase + string.digits
NOBODY = generate_password_hash("no account has this password")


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

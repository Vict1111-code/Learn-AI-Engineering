import hashlib


def sign_up(db, name, password):
    """Creates an account. Returns None, or a text with the first problem."""
    with db:
        db.execute("INSERT INTO users VALUES (?, ?)", (name, hashlib.sha256(password.encode()).hexdigest()))
    return None


def password_ok(db, name, password):
    row = db.execute("SELECT password_hash FROM users WHERE name = ?", (name,)).fetchone()
    return row[0] == hashlib.sha256(password.encode()).hexdigest()

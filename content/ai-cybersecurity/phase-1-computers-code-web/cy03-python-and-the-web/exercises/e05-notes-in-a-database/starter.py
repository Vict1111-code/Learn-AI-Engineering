def add_note(db, owner, text):
    cursor = db.execute(f"INSERT INTO notes (owner, text) VALUES ('{owner}', '{text}')")
    return cursor.lastrowid


def list_notes(db, owner):
    return db.execute(f"SELECT id, text FROM notes WHERE owner = '{owner}'").fetchall()


def get_note(db, owner, note_id):
    return None


def change_note(db, owner, note_id, text):
    return False


def delete_note(db, owner, note_id):
    return False

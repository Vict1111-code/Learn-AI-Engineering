def add_note(db, owner, text):
    with db:
        return db.execute("INSERT INTO notes (owner, text) VALUES (?, ?)", (owner, text)).lastrowid


def list_notes(db, owner):
    return db.execute("SELECT id, text FROM notes WHERE owner = ? ORDER BY id DESC", (owner,)).fetchall()


def get_note(db, owner, note_id):
    row = db.execute("SELECT text FROM notes WHERE id = ? AND owner = ?", (note_id, owner)).fetchone()
    return row[0] if row else None


def change_note(db, owner, note_id, text):
    with db:
        return db.execute("UPDATE notes SET text = ? WHERE id = ? AND owner = ?", (text, note_id, owner)).rowcount == 1


def delete_note(db, owner, note_id):
    with db:
        return db.execute("DELETE FROM notes WHERE id = ? AND owner = ?", (note_id, owner)).rowcount == 1

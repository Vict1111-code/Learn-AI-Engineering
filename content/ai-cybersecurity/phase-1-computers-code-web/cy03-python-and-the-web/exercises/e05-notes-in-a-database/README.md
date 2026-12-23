# E05. Notes in a database

**Scenario.** The nurses' notes must survive a restart, and each note belongs to one person. You write the part that speaks to the database. The website will use *only* these functions. So if they are safe, no page can do anything unsafe with a note.

**Task.** The database connection is given to each function as `db`. The table exists already:

```text
CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT NOT NULL, text TEXT NOT NULL)
```

Write five functions:

| Function | Does | Returns |
| --- | --- | --- |
| `add_note(db, owner, text)` | saves a new note | its `id` |
| `list_notes(db, owner)` | all notes of this owner, the newest (highest `id`) first | a list of `(id, text)` |
| `get_note(db, owner, note_id)` | one note of this owner | its text, or `None` |
| `change_note(db, owner, note_id, text)` | changes one note of this owner | `True` if it was changed, otherwise `False` |
| `delete_note(db, owner, note_id)` | removes one note of this owner | `True` if it was removed, otherwise `False` |

- Every value goes through a `?`.
- Every question contains the owner. Somebody else's note behaves exactly like a note that does not exist.
- Changes are saved: another connection to the same file must see them.

**Hints.** `with db:` saves for you. `db.execute(...)` returns a cursor with `.lastrowid` and `.rowcount`. Remember the comma in `(owner,)`. `fetchone()` returns `None` or a tuple.

**What if** `delete_note` first looked who owns the note, and then deleted it in a second question? It works. But the check and the action are two separate things, and one day someone copies only the second. Put the owner into the `WHERE` of the `DELETE` itself.

**This is a piece of the project.** Copy these five functions into it, unchanged.

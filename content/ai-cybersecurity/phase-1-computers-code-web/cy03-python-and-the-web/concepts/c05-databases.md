---
id: c05
title: Databases and SQL
minutes: 60
---

## Concept

A list in Python is gone when the program stops. A text file stays, but two people cannot safely write to it at the same moment, and finding one line means reading them all. A **database** is a program that keeps data on disk, finds things fast, and lets many people work at once.

It keeps data in **tables**. A table has **columns** (what we know) and **rows** (one for each thing):

| id | owner | text |
| --- | --- | --- |
| 1 | ngozi | order gloves |
| 2 | chuka | call the lab |

You talk to it in a language called **SQL**. Python has a small, complete database built in, called SQLite. It keeps everything in one file.

```python
import sqlite3

db = sqlite3.connect(":memory:")              # a file name keeps it; ":memory:" is for trying things
db.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT NOT NULL, text TEXT NOT NULL)")
db.execute("INSERT INTO notes (owner, text) VALUES ('ngozi', 'order gloves')")
db.execute("INSERT INTO notes (owner, text) VALUES ('chuka', 'call the lab')")

for row in db.execute("SELECT id, owner, text FROM notes"):
    print(row)
```

It prints:

```text
(1, 'ngozi', 'order gloves')
(2, 'chuka', 'call the lab')
```

`PRIMARY KEY` means that every row gets its own number, which is never used for two rows at once.

## Deep dive

**Four sentences do almost everything.**

| You want to | SQL |
| --- | --- |
| add | `INSERT INTO notes (owner, text) VALUES (?, ?)` |
| find | `SELECT id, text FROM notes WHERE owner = ? ORDER BY id` |
| change | `UPDATE notes SET text = ? WHERE id = ?` |
| remove | `DELETE FROM notes WHERE id = ?` |

`WHERE` chooses the rows. **An `UPDATE` or `DELETE` without `WHERE` changes every row in the table.** There is no undo. Try your `WHERE` with a `SELECT` first, as you tried your wildcard with `ls` before `rm`.

**What are the question marks?** They are holes for values, exactly like `{{ }}` in a template. You give the values separately:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT, text TEXT)")
db.execute("INSERT INTO notes (owner, text) VALUES (?, ?)", ("ngozi", "it's Ada's file"))
print(db.execute("SELECT text FROM notes WHERE owner = ?", ("ngozi",)).fetchone())
```

It prints:

```text
("it's Ada's file",)
```

Note the comma in `("ngozi",)`. A tuple with one item needs it. Without the comma, Python sees only a text in brackets, and SQLite complains about the number of values.

**Why not simply use an f-string?** Because of this. Here is a search that somebody wrote the "easy" way. Then a visitor types something unusual:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT, text TEXT)")
db.executemany("INSERT INTO notes (owner, text) VALUES (?, ?)",
               [("ngozi", "order gloves"), ("chuka", "my salary problem"), ("bello", "fire someone in June")])

typed = "ngozi' OR '1'='1"

unsafe = f"SELECT text FROM notes WHERE owner = '{typed}'"
print(unsafe)
print("unsafe:", len(db.execute(unsafe).fetchall()), "notes")

rows = db.execute("SELECT text FROM notes WHERE owner = ?", (typed,)).fetchall()
print("safe:  ", len(rows), "notes")
```

It prints:

```text
SELECT text FROM notes WHERE owner = 'ngozi' OR '1'='1'
unsafe: 3 notes
safe:   0 notes
```

Read the printed SQL slowly. The visitor's quotation mark *ended* the text, and the rest of what he typed became part of the question: "...or 1 equals 1", which is always true. The database obeyed. He now has everybody's notes, including the manager's.

With the question mark, the whole thing is only a strange name. Nobody is called that, so there are 0 notes. This attack is called **SQL injection**. It is more than 25 years old, it still works on real websites, and one habit prevents it: **values always go through `?`.** No exceptions, not even for "a number that I created myself".

It is the third time that you see the same mistake: a log line, a web page, and now a question to a database. Data that somebody else chose was mixed into something that gives orders.

**Saving.** Changes become final with `commit`. The short way is `with db:`, which commits at the end, or undoes everything if an error happens in between:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE stock (item TEXT PRIMARY KEY, boxes INTEGER CHECK (boxes >= 0))")
with db:
    db.execute("INSERT INTO stock VALUES ('gloves', 3), ('masks', 10)")

try:
    with db:
        db.execute("UPDATE stock SET boxes = boxes + 5 WHERE item = 'masks'")
        db.execute("UPDATE stock SET boxes = boxes - 5 WHERE item = 'gloves'")
except sqlite3.IntegrityError as problem:
    print("undone:", problem)
print(db.execute("SELECT item, boxes FROM stock ORDER BY item").fetchall())
```

It prints:

```text
undone: CHECK constraint failed: boxes >= 0
[('gloves', 3), ('masks', 10)]
```

The first change worked and was *taken back*, because the second failed. Both or neither: this is called a **transaction**. Think of moving money between two accounts.

**Let the database protect itself.** `NOT NULL`, `UNIQUE` and `CHECK` are rules that hold even when your Python has a mistake. `UNIQUE` on the username, for example, makes two equal names impossible, even if two people sign up in the same second.

**How many rows did I change?** `cursor.rowcount` tells you. 0 means that nothing matched your `WHERE`. You will need this in the exercise.

## Technical example

This is the piece that your project stands on. The **owner is part of every question**:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT NOT NULL, text TEXT NOT NULL)")

def add_note(owner, text):
    with db:
        return db.execute("INSERT INTO notes (owner, text) VALUES (?, ?)", (owner, text)).lastrowid

def delete_note(owner, note_id):
    with db:
        return db.execute("DELETE FROM notes WHERE id = ? AND owner = ?", (note_id, owner)).rowcount == 1

secret = add_note("bello", "salaries are late")
print("chuka deletes it:", delete_note("chuka", secret))
print("bello deletes it:", delete_note("bello", secret))
```

It prints:

```text
chuka deletes it: False
bello deletes it: True
```

Chuka knows the number of the note. It does not help him. The question is not "delete note 1", but "delete note 1 **if it is Chuka's**". The check is inside the question itself, so that nobody can forget it.

## Real-life scenario

A hotel keeps its bookings in one big spreadsheet on the reception computer. At busy times, two people have it open. Each saves. The second one overwrites what the first one wrote. Two families arrive for room 12.

They ask a cousin to build a small database. He does it in a weekend, with f-strings, and everything works. In August a guest named **O'Brien** arrives. The receptionist types the name, and the program stops with `syntax error near "Brien"`. The cousin laughs: "We do not accept Irish guests!" He removes the quotation marks from names, and it works again.

*What if he had understood the message?* An error like this is an alarm. A *normal* person with a *normal* name just broke the sentence. If a name can break it by accident, somebody can bend it on purpose. The next one will not be called O'Brien. He will type a text that ends the sentence and begins his own.

*What if he removes every quotation mark from everything?* Then Mr. O'Brien's name is wrong on his bill, and numbers, which have no quotation marks at all, are still open. Cleaning is not the cure. Question marks are.

*What if the database has a backup every night?* Then a `DELETE` without `WHERE` costs one day of work, and not the hotel. Always ask for two things: how do I get in safely, and how do I get back?

## Common mistakes

- f-strings, `+` or `%` in SQL.
- `UPDATE` or `DELETE` without `WHERE`.
- Forgetting `commit` or `with db:`, so that everything is gone after a restart.
- `(owner)` where `(owner,)` is needed.
- Asking for a row by its number only, without its owner.
- Putting the database file into Git.

## Check yourself

1. What does `WHERE` do, and what happens without it?
2. Why does `?` stop SQL injection, while removing quotation marks does not?
3. A guest called O'Brien breaks the program. Why should a security person pay attention?
4. What does `with db:` do if an error happens in the middle?
5. Write the SQL for: "change the text of note 7 to 'done', but only if it belongs to ngozi".

## Sources

Composed from the official Python documentation of `sqlite3`, the SQLite documentation (transactions, constraints), Harvard's CS50 lecture on SQL, and OWASP's SQL injection prevention cheat sheet.

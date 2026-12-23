---
id: c02
title: When data becomes a command
minutes: 55
---

## Concept

Imagine you dictate a letter to an assistant: "Write to Mr. Okoro: *Dear Sir, please come on Monday. New paragraph.*" Does the assistant write the words "new paragraph", or does he start a new paragraph? He has to guess, because the *content* and the *instructions* come through the same voice.

Computers have this problem everywhere. When a program glues a stranger's text into a sentence that another program will *obey*, the stranger can write part of the instructions. This is called **injection**. SQL is the famous case, but it happens with every language that one program speaks to another: commands for the operating system, templates, file paths, search filters, and, as you will see in the AI part of this course, prompts.

The repair is always the same idea: **two separate channels.** The instruction goes through one, and the data through another. Then nobody has to guess.

## Deep dive

**See it with your own eyes.** SQLite can show us which sentence it really received. Look at what happens to an ordinary name:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE patients (name TEXT)")
db.execute("INSERT INTO patients VALUES (?)", ("O'Brien",))

name = "O'Brien"
try:
    db.execute(f"SELECT * FROM patients WHERE name = '{name}'")
except sqlite3.OperationalError as problem:
    print("glued:  ", f"... WHERE name = '{name}'", "->", problem)

print("two channels:", db.execute("SELECT * FROM patients WHERE name = ?", (name,)).fetchall())
```

It prints:

```text
glued:   ... WHERE name = 'O'Brien' -> near "Brien": syntax error
two channels: [("O'Brien",)]
```

Mr. O'Brien is not an attacker. He only has an apostrophe in his name, and this apostrophe ended the text too early. The rest of his name was read as SQL. **That is the whole weakness.** If an innocent name can change the sentence, somebody who *wants* to change it can do so on purpose. You do not need to know how. You know enough to repair it.

For this reason, an error message after an apostrophe is one of the most valuable things a user can report. "It is only Mr. O'Brien, he has always had problems with our system" is an alarm.

**What a parameter cannot do.** The `?` stands for a *value*. It cannot stand for the name of a column, for `ASC` or `DESC`, or for a table. So people glue again: "I had to, it does not work with a question mark." The answer is an **allow-list**: the visitor chooses a *word*, and your code chooses the SQL.

```python
ORDERS = {"name": "name ASC", "newest": "id DESC"}                # visitor's word -> our own SQL

def order_by(choice):
    return ORDERS.get(choice, ORDERS["name"])                      # everything unknown becomes the normal order

for choice in ["newest", "name", "something else"]:
    print(f"SELECT name FROM patients ORDER BY {order_by(choice)}")
```

It prints:

```text
SELECT name FROM patients ORDER BY id DESC
SELECT name FROM patients ORDER BY name ASC
SELECT name FROM patients ORDER BY name ASC
```

Now an f-string is fine, because no letter in it comes from outside. A reviewer checks exactly this: *not* "is there an f-string?", but "can a stranger's letter get into it?"

**Two small traps in search.** In `LIKE`, the signs `%` and `_` have a meaning: "anything" and "any one letter". With a parameter, there is no injection, but a visitor who types `%` gets *everything*. If that matters, tell SQL that these signs are ordinary letters:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE patients (name TEXT)")
db.executemany("INSERT INTO patients VALUES (?)", [("Ada",), ("Bola",), ("100% Juice Ltd",)])

def search(words):
    safe = words.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return [n for (n,) in db.execute(r"SELECT name FROM patients WHERE name LIKE ? ESCAPE '\'", (f"%{safe}%",))]

print(search("%"), search("a"))
```

It prints:

```text
['100% Juice Ltd'] ['Ada', 'Bola']
```

**Commands for the operating system.** `os.system("convert " + filename)` gives the text to a *shell*, and a shell has many special signs. The two channels here are a **list**: the program first, then each argument on its own.

```python
import shlex

filename = "holiday photo; final version.png"
print("as one text, a shell sees:", shlex.split("convert " + filename))
print("as a list, the program gets:", ["convert", filename])
```

It prints:

```text
as one text, a shell sees: ['convert', 'holiday', 'photo;', 'final', 'version.png']
as a list, the program gets: ['convert', 'holiday photo; final version.png']
```

The first line has five pieces, and one of them ends with a `;`, which for a shell means "here begins the next command". With `subprocess.run(["convert", filename])`, there is no shell and no guessing. Even better: do not call another program at all, if Python can do it.

**Templates.** `render_template_string("Hello " + name)` is the same mistake again. The visitor writes part of the *template*. The two channels: `render_template_string("Hello {{ name }}", name=name)`.

**What is not a repair:**

- *Removing* quotation marks. Then Mr. O'Brien becomes Mr. OBrien, in a medical file.
- A list of forbidden words. There is always one more way to write it, and a patient may really be called "Drop".
- Checking in the browser. The visitor does not have to use your page.
- "The user of the database has few rights." This is good as a *second* wall. It is not the first.

## Technical example

A repair is finished when a test protects it. This one uses only harmless names, and it works for any function that searches:

```python
import sqlite3

def broken(db, name):
    return [r[0] for r in db.execute(f"SELECT name FROM patients WHERE name = '{name}'")]

def repaired(db, name):
    return [r[0] for r in db.execute("SELECT name FROM patients WHERE name = ?", (name,))]

NAMES = ["Ada", "O'Brien", 'Ada "Queen" Obi', "Dr. Eze; Ward 3", "50% -- see file", "Ngozi\\Test"]

def check(find):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE patients (name TEXT)")
    db.executemany("INSERT INTO patients VALUES (?)", [(n,) for n in NAMES])
    for name in NAMES:
        try:
            result = find(db, name)
        except sqlite3.Error as problem:
            return f"RED, because of {name}: {problem}"
        if result != [name]:
            return f"RED, because of {name}: found {result}"
    return "green"

print("broken:  ", check(broken))
print("repaired:", check(repaired))
```

It prints:

```text
broken:   RED, because of O'Brien: near "Brien": syntax error
repaired: green
```

*What if the test had only `Ada`?* Both are green. The broken one goes live.

*What if you test for one exact dangerous text from the internet?* Then you protect against this one text. The rule "whatever goes in must come out unchanged" protects against all of them.

## Real-life scenario

A school's website has a page to search for pupils. For years, the secretary has known: "If you search for *D'Angelo*, a white page with English text appears. Then you have to press Back." She has told nobody, because it is easy to live with.

A new teacher, who has had one lesson like this one, sees the white page and becomes very quiet. He calls the developer. The search is repaired in ten minutes. Then they look for siblings, and find eleven.

*What if the secretary had reported it on the first day?* Eleven places, open for six years, would have been open for a week. *How would she know that it matters?* Nobody told her. Tell your users: "A white page with strange text is important. Please send us a photo."

*What if the developer had only removed the apostrophe?* The page would look repaired. The pupil D'Angelo could no longer be found, and the weakness would still be there for every other sign.

*What if the white page had shown nothing but "Something went wrong"?* For visitors, that is right. You will see why in lesson 6. But then the detail must be in a log, and somebody must read it.

## Common mistakes

- "It is only an internal page."
- Parameters for the values, and an f-string for `ORDER BY`.
- Cleaning the data when it comes in, and trusting it for ever. It will go to five different sinks, and each has different dangerous signs. Protect *at the sink*.
- Data from your own database treated as safe. A stranger wrote it into the database last week.
- Repairing the one place in the report, and not its siblings.
- Forgetting that a search tool, a filter and a prompt for an AI are languages too.

## Check yourself

1. Explain "two channels" with a letter and its envelope.
2. Why can `?` not be used for `ORDER BY`? What do you do instead?
3. A colleague removes all apostrophes from all forms. Name two things that are now wrong.
4. Which of these need a repair: `execute("... = ?", (x,))`, `execute("... = %s" % x)`, `execute(QUESTIONS[x])`?
5. Your database user can only read. Is injection still a problem?

## Sources

Composed from the OWASP cheat sheets on SQL injection prevention, the SQLite and Python documentation (`sqlite3`, `subprocess`, `shlex`), and Tom Scott's Computerphile video on SQL injection.

**Legal practice:** if you want to see this weakness from the attacker's side, the *Web Security Academy* by PortSwigger has free laboratories for it, linked below this lesson. Use them only there. After each one, come back and write the repair in Python.

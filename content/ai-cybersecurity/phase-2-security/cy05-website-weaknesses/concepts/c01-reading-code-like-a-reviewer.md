---
id: c01
title: Reading code like a reviewer
minutes: 55
---

## Concept

Most weaknesses are found by **reading**. Not by magic, and not by a hacker in a hood. Somebody sits down with a cup of tea, reads the code slowly, and asks at each line: *who was able to choose this value?*

This job has a name, **secure code review**, and it has a great advantage over attacking from outside. From outside, you see what the site answers. From inside, you see what it *could* answer, on the one day a year when somebody types something strange.

A reviewer follows data, and needs two words:

- A **source** is a place where a value comes in from somebody you do not control: a form, the address, a cookie, a file, another company's API.
- A **sink** is a place where a value can do harm if it is wrong: an SQL question, a page, a file name, a command, a redirect, a permission check.

Every classic weakness is the same sentence: **a value travelled from a source to a sink, and nobody checked it on the way.** The names in the next lessons (injection, cross-site scripting, broken access control) only say *which* sink it was.

This module is about finding such paths in code and closing them. You will not learn to break into websites here. You will learn to be the person whose site is hard to break into. If you want to see the other side too, each lesson links to a legal practice laboratory, made exactly for that.

## Deep dive

**Step 1: draw the map.** Before you read one line in detail, list all doors. In Flask, the program can tell you:

```python
from flask import Flask

app = Flask(__name__)

@app.get("/")
def home(): return "hello"

@app.get("/patients/<int:number>")
def patient(number): return "file"

@app.post("/patients/<int:number>/delete")
def delete(number): return "deleted"

for rule in app.url_map.iter_rules():
    if rule.endpoint != "static":
        methods = ",".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
        print(f"{methods:<5} {rule.rule:<34} values from outside: {sorted(rule.arguments)}")
```

It prints:

```text
GET   /                                  values from outside: []
GET   /patients/<int:number>             values from outside: ['number']
POST  /patients/<int:number>/delete      values from outside: ['number']
```

Now you have a list that you can tick off. Reviewers who start at line 1 and stop when they are tired always miss the same door: the last one.

**Step 2: five questions for each door.**

1. **Who** may use it? Where is that checked?
2. Which **values** come in? Are they checked on the server: type, length, allowed set?
3. Where do these values **go**? Follow each one with your finger to its sink.
4. What **changes**? Is POST needed? Can another website trigger it?
5. What happens when something is **wrong**? What does the visitor see, and what do we write down?

**Step 3: search for siblings.** You found one SQL question that is glued together. The same person, on the same day, wrote three more like it. *One finding is a habit until you have proved otherwise.* Search the whole code for the same pattern.

**Step 4: write the test first.** This is what separates a repair from a hope:

1. Write a test that shows the weakness. Run it. It must be **red**.
2. Repair the code.
3. Run it again. Now it is **green**.
4. Leave the test in the project, for ever.

A test that was never red proves nothing. And without the test, somebody will "tidy up" your repair in half a year.

**Harmless markers.** For such tests, you do not need dangerous input. You need a value that is *visibly different* if it is treated as code: the name `O'Brien`, the text `<b>Ada</b>`, the number of somebody else's record. If `O'Brien` causes an error, the value has reached the SQL. If `Ada` becomes bold, the value has reached the page. That is all the proof you need, and nothing can break.

**Tools help, and they are half blind.** A program can find `execute(f"...")` in a second. It cannot know that nurses must not see salaries. Tools find *patterns*. People find *meaning*. Use the tool first, so that your tired eyes are free for the difficult part.

**How to say it.** The person who wrote the code reads your comment. "This is insecure" helps nobody. Better: "`name` comes from the form and becomes part of the SQL text in line 41. A patient called O'Brien already breaks it. With a `?`, it is safe. I added a test." It says what, where, why, and how. It says nothing about the person.

## Technical example

Python can read Python. The module `ast` turns code into a tree, so that we can ask questions about it. Which calls of `execute` get a text that was glued together?

```python
import ast

CODE = '''
def find(db, name):
    return db.execute("SELECT * FROM patients WHERE name = ?", (name,))

def find_all(db, order):
    return db.execute(f"SELECT * FROM patients ORDER BY {order}")

def remove(db, number):
    db.execute("DELETE FROM patients WHERE id = " + number)
'''

for node in ast.walk(ast.parse(CODE)):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "execute":
        question = node.args[0]
        if isinstance(question, (ast.JoinedStr, ast.BinOp)):
            print(f"line {question.lineno}: look here -> {ast.unparse(question)}")
```

It prints:

```text
line 6: look here -> f'SELECT * FROM patients ORDER BY {order}'
line 9: look here -> 'DELETE FROM patients WHERE id = ' + number
```

`JoinedStr` is what Python calls an f-string, and `BinOp` is something with `+` or `%`. The first function is not on the list, because its question is one fixed text.

*What does it miss?* If the text is built two lines above and stored in a variable, this small tool sees only a name. Real tools follow the variable. All of them miss something. "The tool found nothing" is the beginning of a review and not the end.

*What if you use such a tool on code from the internet?* It only reads, and does not run it. That is a great advantage of reading.

## Real-life scenario

A small company sells a booking system to 60 clinics. A new developer, Chidi, gets a boring task in his first week: "Read the code, so that you know it." He makes the map: 48 doors. For each one, he asks the five questions and writes the answers into a table. After two days, the table has 47 lines with a check for the login, and one without: `/export/all`. It was built three years ago for one customer, "for one afternoon".

*What if he had only looked at the pages in the menu?* There is no link to `/export/all`. He would never have seen it. Attackers do not use the menu.

*What if he had said "Who did this nonsense?" in the meeting?* It was the boss. Instead, he wrote: "This door has no check. Here is a test that shows it, and here is the repair, three lines." It was live the same evening.

*What if they had stopped there?* He searched for siblings and found another export without a check, in a part that he had thought was somebody else's job.

*What did it cost?* Two days of a beginner. What it would have cost otherwise: the files of 60 clinics.

## Common mistakes

- Starting to read without a map.
- Reading only what is new. Old code was new once, and nobody looked then either.
- Stopping after the first finding. Tiredness is not a method.
- Repairing without a red test.
- Trusting a value because "our own page sends it". Anybody can send anything.
- Believing that a tool has done the review.
- Comments about people instead of about code.

## Check yourself

1. Explain source and sink with a letter box and a kitchen.
2. Which of these are sources: a cookie, a constant in the code, a file name from an upload, the current time, the answer of a weather API?
3. Why must a test be red first?
4. A tool reports nothing. Write an honest sentence about it for a report.
5. You find `/export/all`. What are your next three steps?

## Sources

Composed from the *OWASP Code Review Guide*, the OWASP Secure Coding Practices checklist, and the Python and Flask documentation (`ast`, `url_map`). The company in the scenario is invented.

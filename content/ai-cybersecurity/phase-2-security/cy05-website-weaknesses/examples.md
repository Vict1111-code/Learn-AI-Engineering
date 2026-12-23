# Worked examples: five reviews, from the first look to the green test

Each example is a small piece of a site that works. That is the difficult part: *it works*. Read the code first, and try to find the problem before you read on.

## Example 1. Technical: from source to sink, with a finger

**The code.** A clinic prints labels for medicine:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE medicine (name TEXT, shelf TEXT); INSERT INTO medicine VALUES ('Paracetamol', 'A1'), ('St. John''s wort', 'B2')")

def label(form):
    name = form["name"].strip()
    title = name.title()
    row = db.execute("SELECT shelf FROM medicine WHERE name = '" + name + "'").fetchone()
    return f"{title}: shelf {row[0]}"

print(label({"name": "Paracetamol"}))
try:
    print(label({"name": "St. John's wort"}))
except sqlite3.OperationalError as problem:
    print("broken:", problem)
```

It prints:

```text
Paracetamol: shelf A1
broken: near "s": syntax error
```

**With a finger.** Source: `form["name"]`. It goes into `name`. From there, it goes to *two* places: into `title`, and into the SQL text. The second is a sink, and the value is glued.

**The repair, and then the second look:**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE medicine (name TEXT, shelf TEXT); INSERT INTO medicine VALUES ('Paracetamol', 'A1'), ('St. John''s wort', 'B2')")

def label(form):
    name = form.get("name", "").strip()
    row = db.execute("SELECT shelf FROM medicine WHERE name = ?", (name,)).fetchone()
    return f"{name}: shelf {row[0]}" if row else "We do not have this."

for name in ["St. John's wort", "Aspirin", ""]:
    print(label({"name": name}))
```

It prints:

```text
St. John's wort: shelf B2
We do not have this.
We do not have this.
```

**What if** you had stopped after the `?`? "Aspirin" is not in the table, `row` is `None`, and `row[0]` is a crash. When you repair a line, read its neighbours too.

## Example 2. Real life: the protection that made it worse

**The question.** A hotel lets guests write comments. After an incident, a developer adds this. Is it repaired?

```python
def clean(text):
    return text.replace("<script>", "")

for text in ["Nice hotel!", "I love <script> writing", "Room < 20 square metres", "<b>Great</b>"]:
    print(repr(clean(text)))
```

It prints:

```text
'Nice hotel!'
'I love  writing'
'Room < 20 square metres'
'<b>Great</b>'
```

No. He made a list with *one* bad thing. The last line shows it: other tags still go through. And the second line shows something else: he changed the words of an honest guest.

**What is right?** Save exactly what the guest wrote, and escape it *where it is shown*. `Room < 20 square metres` then appears as `Room < 20 square metres`. Nothing is lost, and nothing is obeyed.

**What if** the hotel's old page used `| safe` somewhere? Then escaping is switched off there. A list of all `| safe` in the project takes one second: `grep -rn "safe" templates/`.

## Example 3. Technical: the check that is there, and in the wrong place

**The code.** Which of these two functions can you leave as it is?

```python
orders = {1: {"owner": "ada", "total": 20}, 2: {"owner": "bola", "total": 900}}

def page(user, number):                            # shows the page with the button
    if orders[number]["owner"] != user:
        return "404"
    return "page with a [Cancel] button"

def cancel(user, number):                          # does the work
    orders[number]["total"] = 0
    return "cancelled"

print("ada looks at order 2:  ", page("ada", 2))
print("ada cancels order 2:   ", cancel("ada", 2))
print("what bola now has:     ", orders[2])
```

It prints:

```text
ada looks at order 2:   404
ada cancels order 2:    cancelled
what bola now has:      {'owner': 'bola', 'total': 0}
```

Ada never saw the button. She did not need it. The check protects the *picture* of the door.

**The repair** is a function that gives you the order *only if it is yours*. Then it is impossible to forget the check, because without it, you do not have the order:

```python
orders = {1: {"owner": "ada", "total": 20}, 2: {"owner": "bola", "total": 900}}

def my_order(user, number):
    order = orders.get(number)
    if order is None or order["owner"] != user:
        raise LookupError("404")
    return order

def cancel(user, number):
    my_order(user, number)["total"] = 0
    return "cancelled"

for user, number in [("ada", 2), ("ada", 99), ("ada", 1)]:
    try:
        print(user, number, cancel(user, number))
    except LookupError as problem:
        print(user, number, problem)
```

It prints:

```text
ada 2 404
ada 99 404
ada 1 cancelled
```

**What if** the next programmer adds `refund(user, number)`? He needs the order, looks how the others do it, and uses `my_order`. Good design makes the safe way the lazy way.

## Example 4. Technical: a red test, a repair, a green test

**The question.** "After five wrong attempts, wait." A colleague says that it is done. How do you check it without waiting for five minutes?

```python
class Login:
    def __init__(self, clock):
        self.clock, self.wrong = clock, {}
    def attempt(self, name, password):
        tries = [t for t in self.wrong.get(name, []) if self.clock() - t < 300]
        if len(tries) >= 5:
            return "wait"
        if password == "right":
            self.wrong.pop(name, None)
            return "ok"
        self.wrong[name] = tries + [self.clock()]
        return "wrong"

now = [1000]
login = Login(lambda: now[0])
print([login.attempt("ngozi", "x") for _ in range(6)])
print("the right password, too early:", login.attempt("ngozi", "right"))
now[0] += 299
print("one second before the end:    ", login.attempt("ngozi", "right"))
now[0] += 1
print("five minutes later:           ", login.attempt("ngozi", "right"))
print("somebody else was never blocked:", login.attempt("chuka", "right"))
```

It prints:

```text
['wrong', 'wrong', 'wrong', 'wrong', 'wrong', 'wait']
the right password, too early: wait
one second before the end:     wait
five minutes later:            ok
somebody else was never blocked: ok
```

The clock is a function that we give to the class. In the test, *we* decide what time it is. Five minutes take no time at all.

**What if** you tested only the first line? You would not know whether the lock ever opens again. A protection that locks out honest people for ever is also a weakness: it is lost availability.

## Example 5. Real life: writing the finding

**The question.** You found that nurses can make themselves managers. How do you write it, so that it is repaired this week, and nobody is ashamed?

> **Any nurse can become a manager.** *Where:* `POST /me`, in `save_profile`. *What happens:* the function saves every field of the form, and not only the telephone number. If somebody adds the field `role`, it is saved too. *What it means:* a nurse can delete bookings and download the list of all patients. *Risk: high.* It needs an account, but no special knowledge. *I tried it* only with my own test account, on my own copy, and changed it back. *Repair:* accept only `phone` and `website`, 2 lines. *The test* `test_nobody_can_change_the_own_role` is red today, and green after the repair. *Siblings:* I looked at the other three functions that save forms. They are fine.

Everything is in it: where, what, so what, how bad, how you know, how to repair it, how to check it, and where else you looked.

**What if** you leave out "siblings"? The first question will be: "Is it only there?" Answer it before it is asked.

**What if** you write "the developer forgot basic security"? Now the discussion is about the developer.

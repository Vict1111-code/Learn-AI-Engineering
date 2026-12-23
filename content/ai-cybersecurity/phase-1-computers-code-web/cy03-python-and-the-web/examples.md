# Worked examples: the same idea in four places

Every serious weakness in this module comes from one mistake: something that a visitor chose was treated as an order. Watch for it in each example.

## Example 1. Technical: a test that thinks like an attacker

**The question.** "My form accepts an age from 0 to 120. Is it safe?" The programmer tried 34. We try what he did not:

```python
from flask import Flask, request

app = Flask(__name__)

@app.post("/age")
def age():
    text = request.form.get("age", "")
    if not text.isdigit() or int(text) > 120:
        return "Please give an age from 0 to 120.", 400
    return f"You are {int(text)}"

browser = app.test_client()
for typed in ["34", "0", "120", "121", "-1", "", "3.5", "<b>3</b>", "0034"]:
    print(repr(typed), browser.post("/age", data={"age": typed}).status_code)
print("no field at all", browser.post("/age").status_code)
```

It prints:

```text
'34' 200
'0' 200
'120' 200
'121' 400
'-1' 400
'' 400
'3.5' 400
'<b>3</b>' 400
'0034' 200
no field at all 400
```

One loop, ten visitors. Is `0034` a problem? Perhaps not here, because we show `int(text)` and not what was typed. In a customer number it would be. Tests make you *decide* such things and not discover them in August.

**What if** he had tested only 34? He would have said "it works", and it does, for people who type 34.

## Example 2. Technical: one search box, three layers

**The question.** "Let the staff search the medicine list." The text from the box goes to the database, and then onto the page. That is two dangerous places, so it needs two protections:

```python
import sqlite3
from flask import Flask, render_template_string, request

app = Flask(__name__)
db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE medicine (name TEXT, boxes INTEGER)")
db.executemany("INSERT INTO medicine VALUES (?, ?)", [("paracetamol", 40), ("amoxicillin", 12), ("artemether", 7)])

PAGE = "<p>Results for {{ words }}: {% for name, boxes in rows %}{{ name }} ({{ boxes }}) {% endfor %}</p>"

@app.get("/search")
def search():
    words = request.args.get("q", "").strip()[:50]
    rows = db.execute("SELECT name, boxes FROM medicine WHERE name LIKE ? ORDER BY name", (f"%{words}%",)).fetchall()
    return render_template_string(PAGE, words=words, rows=rows)

browser = app.test_client()
print(browser.get("/search?q=a").text)
print(browser.get("/search?q=' OR '1'='1").text)
print(browser.get("/search?q=<i>x</i>").text)
```

It prints:

```text
<p>Results for a: amoxicillin (12) artemether (7) paracetamol (40) </p>
<p>Results for &#39; OR &#39;1&#39;=&#39;1: </p>
<p>Results for &lt;i&gt;x&lt;/i&gt;: </p>
```

The `%` signs mean "anything before and after". Look where they are: in the *value*, not in the SQL. And `[:50]` is the third layer, because nobody needs to search with a million letters.

**What if** you protected only the database? Then the search page becomes the place from which a script attacks the staff. Each place where data *goes* needs its own protection.

## Example 3. Real life: the sign-up list for free glasses

**The question.** A charity offers 50 pairs of glasses. People sign up on a small website, one pair for each phone number. On the first evening, there are 83 names for 50 pairs.

The code counted the rows, saw 49, and added one. But 34 people pressed the button in the same second. Every one of them was told "49, there is still room".

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE places (number INTEGER PRIMARY KEY, phone TEXT UNIQUE)")
with db:
    db.executemany("INSERT INTO places (number) VALUES (?)", [(n,) for n in range(1, 4)])       # only 3 pairs, to keep it short

def sign_up(phone):
    try:
        with db:
            taken = db.execute("""UPDATE places SET phone = ?
                                  WHERE number = (SELECT MIN(number) FROM places WHERE phone IS NULL)""", (phone,))
        return "yes" if taken.rowcount else "sorry, all gone"
    except sqlite3.IntegrityError:
        return "you are already on the list"

for phone in ["0801", "0802", "0801", "0803", "0804"]:
    print(phone, sign_up(phone))
```

It prints:

```text
0801 yes
0802 yes
0801 you are already on the list
0803 yes
0804 sorry, all gone
```

The places exist *before* the people come, like chairs in a room. Each person sits on a free chair in one single step, so there is no moment between looking and sitting. `UNIQUE` makes sure that nobody has two.

**What if** he checks for the phone number in Python first, and adds it afterwards? Then there is a moment in between again, and someone with two browser tabs gets two pairs. Let the database keep the promise.

## Example 4. Technical: sending less

**The question.** "Give the app the doctor's opening times." The table also contains the doctor's private number:

```python
import json

row = {"id": 4, "name": "Dr. Eze", "days": "Mon to Wed", "private_phone": "0803 000 0000", "salary": 450000}

print("everything:", len(json.dumps(row)), "characters, including the salary")

PUBLIC = ("name", "days")
print("chosen:    ", json.dumps({field: row[field] for field in PUBLIC}))
```

It prints:

```text
everything: 102 characters, including the salary
chosen:     {"name": "Dr. Eze", "days": "Mon to Wed"}
```

**What if** you wrote the opposite, a list of fields to *hide*? It works until somebody adds a new column, `illness_leave`, next year. Nobody remembers the list, and the new column goes out to everybody. A list of what is allowed fails safely: the new field is simply not sent until somebody decides that it should be.

## Example 5. Real life: "it is only for our staff"

**The question.** A shop owner has a page `/all-customers` for herself. There is no link to it anywhere. "Nobody knows the address," she says. "Do I really need a login?"

Who could know the address?

- The **browser history** of every computer on which she opened it.
- The **server log**, which the hosting company, and the next developer, can read.
- Every **website that she visits from there**, if the address is passed on.
- Anybody who **guesses**. `/admin`, `/all-customers` and `/backup.zip` are in the lists that attackers try on every website, every day.
- The former employee whom she told.

**What if** she makes the address long and random? Better. It is now a password that everybody writes into history and logs, that never changes, and that is the same for all. It is a bad password.

**What should she do?** The same as for every other page: ask who it is, and whether they may. Four lines of code. Hiding is not protecting.

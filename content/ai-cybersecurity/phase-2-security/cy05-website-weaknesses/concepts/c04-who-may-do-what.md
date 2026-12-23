---
id: c04
title: Who may do what
minutes: 60
---

## Concept

At the hotel, the receptionist checks your passport. Now she knows *who* you are. This does not mean that you may go into the kitchen, or into room 212.

Two different questions, and mixing them up is the most common serious mistake on the web:

- **Authentication**: who are you?
- **Authorization**: may *you* do *this*, to *this thing*, *now*?

The login answers the first question once. The second must be answered **at every single request**, on the server. If a check is missing somewhere, we call it **broken access control**. In OWASP's list of the greatest web risks, it is number one, and has been for years.

Why is it so common? Because a missing check is *invisible*. The page works. The demonstration works. All tests with normal users are green. Nothing in the code is wrong. Something is *not there*, and human eyes are very bad at seeing what is not there.

## Deep dive

**Four levels, and each can be forgotten:**

| Level | The question | Forgotten, it looks like this |
| --- | --- | --- |
| **Door** | May this person use this page at all? | a nurse opens `/admin/users` |
| **Thing** | May this person touch *this* record? | nurse Ngozi opens the file of a patient in another clinic |
| **Field** | May this person see or change this field? | a nurse sends `role=manager` along with her new telephone number |
| **Moment** | Is it allowed now, in this state? | somebody changes an invoice that is already paid |

You know the second from Module 3. The third surprises most people.

**The field that nobody showed.** A programmer writes a short, elegant line: "take everything that the form sent, and save it."

```python
user = {"name": "ngozi", "phone": "0803", "role": "nurse"}

def update_all(user, form):
    return {**user, **form}

ALLOWED = {"phone"}
def update_allowed(user, form):
    return {**user, **{field: value for field, value in form.items() if field in ALLOWED}}

form = {"phone": "0805", "role": "manager"}
print("everything:", update_all(user, form))
print("allowed:   ", update_allowed(user, form))
```

It prints:

```text
everything: {'name': 'ngozi', 'phone': '0805', 'role': 'manager'}
allowed:    {'name': 'ngozi', 'phone': '0805', 'role': 'nurse'}
```

The page has only one field, for the telephone. But the form belongs to the visitor (Module 1!), and he can add what he likes. This is called **mass assignment**. The repair is a list of the fields that this person may change. The same is true in the other direction: choose which fields you *send*, as you did with JSON.

**No by default.** There are two ways to write rules. "Everything is open, except..." or "everything is closed, except...". What happens when somebody adds a new page and forgets to think about it?

- In the first world, it is open to everybody, and nobody notices.
- In the second, it is closed to everybody, and in five minutes somebody calls: "The new page does not work."

**Choose the mistake that is loud.** In Flask, one function before every request can close everything that is not on a list:

```python
from flask import Flask, abort, request, session

app = Flask(__name__)
app.secret_key = "only for this example"
PUBLIC = {"login"}

@app.before_request
def closed_by_default():
    if request.endpoint not in PUBLIC and "user" not in session:
        abort(401)

@app.get("/login")
def login(): return "please sign in"

@app.get("/new-page")                      # the programmer forgot to think about permissions
def new_page(): return "secret plans"

browser = app.test_client()
print(browser.get("/login").status_code, browser.get("/new-page").status_code)
```

It prints:

```text
200 401
```

**Rules in one place.** If the sentence "only managers may delete" is written in nine places, then there are nine sentences, and one day they will be different. Write a *table*, and one function that reads it:

```python
RULES = {
    "read booking":   {"nurse", "manager"},
    "delete booking": {"manager"},
    "read salaries":  {"manager"},
}

def may(role, action):
    return role in RULES.get(action, set())        # an unknown action is allowed for nobody

for role in ["nurse", "manager", None]:
    print(role, [action for action in RULES if may(role, action)])
print("a typing mistake:", may("manager", "delete bookings"))
```

It prints:

```text
nurse ['read booking']
manager ['read booking', 'delete booking', 'read salaries']
None []
a typing mistake: False
```

Look at the last line. Somebody wrote `bookings` with an `s`. The answer is no. The mistake is loud.

**403 or 404?** `403` says: "It exists, and you may not." `404` says: "There is nothing here." For the things of other people, 404 is better, because the number itself can be a secret. For a page that everybody knows, such as `/admin`, 403 is honest and helps the user.

**Long random numbers are not a permission.** "Our links are so long that nobody can guess them." This helps a little. But addresses are written into histories, logs, screenshots and emails. A link that opens without asking who you are is a key that everybody photocopies.

**Hiding is not forbidding.** A button that is not shown to nurses is good design. It is not a protection. The protection is in the function behind the button.

## Technical example

Because a missing check is invisible, you need a test that looks at *all* doors with *all* roles, and compares the result with a table that a human has written. Then no door can be forgotten:

```python
from flask import Flask, abort, request

app = Flask(__name__)
role = lambda: request.headers.get("X-Test-Role")          # a stand-in for the session, only for this example

@app.get("/bookings")
def bookings():
    return "list" if role() in ("nurse", "manager") else abort(403)

@app.get("/salaries")
def salaries():
    return "list" if role() else abort(403)                 # somebody only checked for "signed in"

@app.get("/export")
def export(): return "everything"                           # nobody checked anything

EXPECTED = {
    "/bookings": {"nurse", "manager"},
    "/salaries": {"manager"},
}

for rule in app.url_map.iter_rules():
    if rule.endpoint == "static":
        continue
    got = {r for r in ("nobody", "nurse", "manager") if app.test_client().get(rule.rule, headers={"X-Test-Role": r} if r != "nobody" else {}).status_code == 200}
    want = EXPECTED.get(rule.rule)
    if want is None:
        print(f"{rule.rule:<10} NOT IN THE TABLE, open for {sorted(got)}")
    elif got != want:
        print(f"{rule.rule:<10} WRONG: open for {sorted(got)}, should be {sorted(want)}")
    else:
        print(f"{rule.rule:<10} ok")
```

It prints:

```text
/bookings  ok
/salaries  WRONG: open for ['manager', 'nurse'], should be ['manager']
/export    NOT IN THE TABLE, open for ['manager', 'nobody', 'nurse']
```

Notice that the test asks the *program* which doors exist, and not a list that you wrote. A new door without a line in the table makes the test red. From this day on, nobody can add a page without deciding who may use it.

*What if the table is wrong?* Then the test protects the wrong rule. For this reason, show the table to the manager and not only to programmers. It is short, and she can read it.

## Real-life scenario

A tax office has an app. You sign in, and see your letters. Each letter has an address like `/letters/80417`. A retired man, who likes numbers, wonders what 80418 is. It is the letter of a woman in another city. With her name, her income, and her debts.

*Was he a hacker?* He added one. A child could do it.

*Was the site insecure in every other way?* No. It had long passwords, a second factor, encryption, and a certificate on the wall. All of this answers the *first* question. Nobody had asked the second.

*What if the numbers had been random?* He would not have found it by curiosity. But the first forwarded email with a link would have opened the letter for the wrong person.

*What if there had been one test, "user A asks for the letter of user B"?* It would have been red on the first day. It is the cheapest test in this whole course.

*What did he do?* He took no more letters. He wrote down the time and the address, and called the office. They answered: "Thank you", and repaired it in two hours. He was lucky. In Module 4, you learned how to do it so that it does not need luck.

## Common mistakes

- Checking only whether somebody is signed in.
- Checking on the page with the button, and not in the function that does the work.
- `if user["role"] != "nurse": allow`. Tomorrow there is a new role, `guest`.
- Taking the role or the owner from the form, a hidden field, or a cookie without a signature.
- Forgetting the other way in: the API for the app, the export, the search, the PDF.
- Fourteen checks, in fourteen slightly different versions.
- Tests only with the administrator's account.

## Check yourself

1. Authentication or authorization: a password, a cinema ticket, a passport, the sign "staff only"?
2. Name the four levels, with one example each from a school.
3. Why is a missing check harder to see than a wrong one?
4. Which mistake is better: a page that is closed by accident, or one that is open by accident? Why?
5. Someone says: "The button is only visible for managers." What do you ask?

## Sources

Composed from *A01: Broken Access Control* in the OWASP Top 10 of 2025, the OWASP Authorization Cheat Sheet, and the Flask documentation. The tax office is invented, but such stories appear in the news every year.

**Legal practice:** the *Web Security Academy* has laboratories about access control, linked below this lesson.

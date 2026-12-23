---
id: c06
title: Logins, sessions and who may do what
minutes: 65
---

## Concept

Three different questions hide behind the word "login". Keep them apart, and most login mistakes disappear.

1. **Who are you?** You prove it with a password. This is *authentication*.
2. **Are you still the same person?** HTTP forgets you after every request, so the site gives you a cookie to show each time. This is the *session*.
3. **May you do this?** Ngozi is logged in. That does not mean that she may read Bello's notes. This is *authorization*.

A site can be perfect at the first two and fail at the third. That is the most common serious weakness on the web today. OWASP, which collects such data from many companies, puts broken access control in first place.

## Deep dive

**Never store a password.** Databases are stolen, and people use the same password everywhere. If the passwords are in the table, a stolen notes website opens your users' email.

Store a **hash** instead: a fingerprint of the password. From the password you can always calculate the fingerprint. From the fingerprint you cannot calculate the password.

```python
from werkzeug.security import check_password_hash, generate_password_hash

stored = generate_password_hash("four tired goats sing")
print(stored.split("$")[0])
print(check_password_hash(stored, "four tired goats sing"))
print(check_password_hash(stored, "Four tired goats sing"))

again = generate_password_hash("four tired goats sing")
print("the same password twice, the same hash?", stored == again)
```

It prints:

```text
scrypt:32768:8:1
True
False
the same password twice, the same hash? False
```

(This takes a moment. That is deliberate.)

Three ideas make it strong:

- **It cannot be reversed.** An attacker can only guess: hash a guess, and compare.
- **Salt.** A random text is mixed into each hash, and stored next to it. For this reason, the two hashes above are different. Without salt, everybody with the password `123456` would have the same hash, and an attacker would break them all at once.
- **It is slow on purpose.** `scrypt` needs time and memory. For one login, a tenth of a second is nothing. For somebody who wants to try ten billion guesses on one stolen hash, it is more than thirty years on the same computer. Ordinary hashes such as SHA-256 are made to be *fast*, which makes them wrong for passwords.

Never invent your own. Use the function that experts wrote and tested.

**One message for both mistakes.** "Unknown user" and "wrong password" are helpful, also for an attacker: he can find out who has an account. On a website of a clinic for a certain illness, that alone is a leak. Say `Wrong name or password` in both cases.

```python
from werkzeug.security import check_password_hash, generate_password_hash

USERS = {"ngozi": generate_password_hash("four tired goats sing")}
NOBODY = generate_password_hash("no one has this password")

def login_ok(name, password):
    stored = USERS.get(name, NOBODY)
    return check_password_hash(stored, password) and name in USERS

print(login_ok("ngozi", "four tired goats sing"))
print(login_ok("ngozi", "wrong"), login_ok("nobody", "wrong"))
```

It prints:

```text
True
False False
```

Why check a password for a user who does not exist? Because otherwise the answer comes back *faster* for unknown names, and an attacker with a stopwatch still learns who has an account.

**The session.** After the login, Flask puts a small dictionary into a cookie. You use it like this:

```python
from flask import Flask, redirect, session

app = Flask(__name__)
app.secret_key = "only-for-this-example"

@app.get("/pretend-login")
def pretend_login():
    session.clear()
    session["user"] = "ngozi"
    return redirect("/me")

@app.get("/me")
def me():
    if "user" not in session:
        return redirect("/login")
    return f"You are {session['user']}"

stranger, ngozi = app.test_client(), app.test_client()
print(stranger.get("/me").headers["Location"])
ngozi.get("/pretend-login")
print(ngozi.get("/me").text)
print(stranger.get("/me").status_code)
```

It prints:

```text
/login
You are ngozi
302
```

Two pretend browsers, two separate cookies. `session.clear()` before the login throws away anything that was there before.

**The cookie is signed, not secret.** Anybody can *read* what is in it. Nobody can *change* it without your key:

```python
import base64
from flask import Flask, session

app = Flask(__name__)
app.secret_key = "only-for-this-example"

@app.get("/")
def home():
    if "user" not in session:
        session["user"] = "ngozi"
    return session["user"]

browser = app.test_client()
cookie = browser.get("/").headers["Set-Cookie"].split(";")[0].removeprefix("session=")
payload = cookie.split(".")[0]
print(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))

forged = base64.urlsafe_b64encode(b'{"user":"bello"}').decode().rstrip("=") + "." + cookie.split(".", 1)[1]
browser.set_cookie("session", forged)
print("with the forged cookie I am:", browser.get("/").text)
```

It prints:

```text
b'{"user":"ngozi"}'
with the forged cookie I am: ngozi
```

The forged cookie said `bello`. The signature did not fit, so Flask threw the whole cookie away and started again. From this follow two rules:

1. **Never put a secret into the session.** A name or a number is fine.
2. **The `secret_key` is the key to every account.** Whoever has it can sign a cookie for anybody. Make it long and random, `secrets.token_hex(32)`, and read it from the environment. It never goes into Git.

**Cookie settings.** Set these three:

```text
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,      # scripts in the page cannot read it
    SESSION_COOKIE_SAMESITE="Lax",     # other websites cannot make your browser send it with a POST
    SESSION_COOKIE_SECURE=True,        # only over HTTPS. Leave it out while you develop on http://127.0.0.1
)
```

The second one stops a trick called **cross-site request forgery**: you are logged in to your notes, you open an evil page in another tab, and that page quietly sends "delete note 7" to your notes site. Without `SameSite`, your browser would helpfully add your cookie. It works only because deleting needs a POST. A delete that works with a simple *link* would still be open.

**Check on every single request.** Hiding the "delete" button from other users protects nothing. The address is still there, and you know how to write a request by hand. *The server must ask, each time: who is this, and may they do this, to this thing?*

## Technical example

Here is the mistake, and the repair. Both functions show one note:

```python
from flask import Flask, abort, session

app = Flask(__name__)
app.secret_key = "only-for-this-example"
NOTES = {1: {"owner": "ngozi", "text": "order gloves"}, 2: {"owner": "bello", "text": "fire someone in June"}}

@app.get("/as/<name>")
def become(name):
    session["user"] = name
    return "ok"

@app.get("/broken/<int:number>")
def broken(number):
    if "user" not in session:
        abort(401)
    return NOTES[number]["text"]

@app.get("/repaired/<int:number>")
def repaired(number):
    note = NOTES.get(number)
    if note is None or note["owner"] != session.get("user"):
        abort(404)
    return note["text"]

ngozi = app.test_client()
ngozi.get("/as/ngozi")
print("broken:  ", ngozi.get("/broken/2").text)
print("repaired:", ngozi.get("/repaired/2").status_code, ngozi.get("/repaired/99").status_code)
print("her own: ", ngozi.get("/repaired/1").text)
```

It prints:

```text
broken:   fire someone in June
repaired: 404 404
her own:  order gloves
```

`broken` asks "is somebody logged in?" and stops there. Ngozi changes a 1 into a 2 in the address, and reads the manager's private note. No tool, no skill.

`repaired` answers **404 for a note that is not hers, exactly as for a note that does not exist**. With "403, forbidden" she would at least learn that note 2 exists, and could count how many notes the manager writes.

This weakness is called **IDOR**, *insecure direct object reference*. Look at any address with a number in it, and you will think of it from now on.

## Real-life scenario

A clinic sends its patients a link to their test results: `https://results.example/report?id=20714`. To see it, you need an account and a good password. The developer was proud of the login: strong hashing, and a lock after ten wrong attempts.

A patient sees her result. She is curious, changes 20714 to 20715, and presses Enter. There is a stranger's HIV test, with the full name.

*What was protected?* The front door. *What was not?* Every room behind it. The system asked "are you a patient?" and never "are you *this* patient?".

*What if the numbers had been long and random, like `f3a9…`?* She could not have guessed the next one. That helps, but links are forwarded, stay in the browser's history, and end up in logs. Random numbers make a bad lock harder to find. They are not a lock.

*What if a test had existed that logs in as patient A and asks for the report of patient B?* It takes five lines. It would have failed on the first day. You will write exactly that test in your project, and it is the most valuable test in the whole course.

*What should she do now?* Tell the clinic, privately, and not look at a third one. The first was an accident. The second would be a choice.

## Common mistakes

- Storing passwords as text, or with SHA-256, or "encrypted".
- "Unknown user" and "wrong password" as two messages.
- The secret key in the code.
- Checking only that *somebody* is logged in.
- Hiding buttons instead of checking on the server.
- Taking the user's name from a form field or the address, and not from the session.
- Logout or delete as a simple link.

## Check yourself

1. Explain authentication, session and authorization with the example of a hotel.
2. Two people have the same password. Why are their hashes different, and why is that good?
3. Why is it bad if password hashing is fast?
4. You find the `secret_key` of a site on GitHub. What can you do with it, and what must the owner do?
5. Write, in words, the test that would have found the problem with the test results.

## Sources

Composed from the Flask documentation (sessions, security considerations) and Werkzeug's `security` module, OWASP's cheat sheets on password storage, authentication, authorization and cross-site request forgery, the OWASP Top 10 (2025) entry on broken access control, and Computerphile's video on storing passwords.

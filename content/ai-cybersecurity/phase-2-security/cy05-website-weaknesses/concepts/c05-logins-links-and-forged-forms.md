---
id: c05
title: Logins, links and forged forms
minutes: 60
---

## Concept

In Module 3, you built a good login. This lesson is about everything *around* it, because attackers rarely break the front door. They look for the window next to it:

- **"Forgot your password?"** is a second login, and often a much weaker one.
- **Trying many times** makes every short secret guessable.
- **The browser itself** can be used: it sends your cookie along, even if *another* website asked for it.

The question for all three is the same: **how sure are we that this request is really what this person wants?**

## Deep dive

**The reset link.** A person has forgotten her password. You send her a link. Whoever has the link *is* her. So it must be at least as strong as a password:

| Rule | Why |
| --- | --- |
| Made with `secrets`, at least 32 random bytes | nobody can guess or calculate it |
| Stored only as a **hash** | whoever steals the database cannot use the open links |
| Works **once** | the link stays in the mailbox for years |
| Ends after a short time | a computer in a library, tomorrow |
| The same answer for known and unknown addresses | "This address is not registered" tells who is a customer |
| After the change: end all open sessions | perhaps the thief is already inside |

Why is a fast hash enough here, when passwords need a slow one? Because of what is hashed. A password is chosen by a human, and there are perhaps a million likely ones. The link has 32 random bytes. Nobody can try them all, however fast.

```python
import hashlib, secrets

token = secrets.token_urlsafe(32)
stored = hashlib.sha256(token.encode()).hexdigest()

print("sent by email:", len(token), "characters")
print("in the database:", len(stored), "characters, and not the same:", stored != token)
print("possible values: more than 10 to the power of", len(str(2 ** 256)) - 1)
```

It prints:

```text
sent by email: 43 characters
in the database: 64 characters, and not the same: True
possible values: more than 10 to the power of 77
```

**Six digits are not 32 bytes.** Codes by text message are short, because humans must type them. One million possibilities. Without a limit, a program tries them all in minutes. So a short secret *always* needs a limit on attempts, and a very short life:

```python
attempts_allowed, codes = 5, 1_000_000
print(f"chance with {attempts_allowed} attempts: 1 in {codes // attempts_allowed:,}")
print(f"without a limit, at 100 per second: all codes in {codes / 100 / 3600:.1f} hours")
```

It prints:

```text
chance with 5 attempts: 1 in 200,000
without a limit, at 100 per second: all codes in 2.8 hours
```

**What do you count?** Per name, per address, or both? If you count per *name*, anybody can lock out Ngozi by typing nonsense. If you count per *address*, an attacker uses many addresses, and a whole clinic behind one router is locked out together. There is no perfect answer. A common mixture: a small waiting time per name that grows, a higher limit per address, and a message to the user when something strange happens. Count on the *server*, never in a cookie: the visitor simply deletes it.

**The forged form.** Now the strangest one. You are signed in at `clinic.example`. In another tab, you open a page with cat pictures. This page contains an invisible form that points to *your clinic's* address, and sends itself. **Your browser sends the request, and it kindly adds your cookie**, because it always does when it speaks to `clinic.example`. The server sees a genuine session. It cannot see that you were looking at cats.

This is called **cross-site request forgery**, or **CSRF**. The attacker cannot read the answer. He does not need to. "Delete booking 7" has already happened.

Three protections, and you want all of them:

1. **Nothing changes by GET.** An `<img>` or a link is enough to send a GET.
2. **`SameSite=Lax`** on the cookie: the browser does not send it along when *another* site sends a POST. You have this since Module 3. It helps a lot, but it depends on the browser, and other pages under the same domain do not count as "another site".
3. **A secret in the form.** Your server puts a random value into each form and into the session. The cat page cannot read your page, so it does not know the value:

```python
import hmac, secrets
from flask import Flask, abort, render_template_string, request, session

app = Flask(__name__)
app.secret_key = "only for this example"

def csrf_token():
    return session.setdefault("csrf", secrets.token_urlsafe(32))

app.jinja_env.globals["csrf_token"] = csrf_token

@app.before_request
def check_csrf():
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        sent, expected = request.form.get("csrf", ""), session.get("csrf", "")
        if not expected or not hmac.compare_digest(sent.encode(), expected.encode()):
            abort(400)

@app.route("/", methods=["GET", "POST"])
def home():
    return "saved" if request.method == "POST" else render_template_string('<form method="post"><input type="hidden" name="csrf" value="{{ csrf_token() }}"></form>')

browser = app.test_client()
page = browser.get("/").text
token = page.split('value="')[1].split('"')[0]
print("our own form:   ", browser.post("/", data={"csrf": token}).status_code)
print("a forged form:  ", browser.post("/", data={}).status_code)
```

It prints:

```text
our own form:    200
a forged form:   400
```

Look at `not expected`. Without it, a visitor without a session has the expected value `""`, and an empty field would fit. *Two empty things are equal.* This small mistake is found again and again in real systems.

In real projects, take the finished part: *Flask-WTF* does exactly this. You wrote it once, so that you know what you are switching on.

**The redirect after the login.** "After you sign in, we bring you back to where you were": `/login?next=/bookings`. And if `next` is `https://clinlc.example`? Your genuine login page sends people to a copy with one wrong letter, which says "wrong password, please try again". Accept only paths on your own site:

```python
from urllib.parse import urlsplit

def safe_next(target):
    parts = urlsplit(target)
    if parts.scheme or parts.netloc or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return "/"
    return target

for target in ["/bookings?day=2", "https://clinlc.example/", "//clinlc.example/", "bookings", ""]:
    print(f"{target!r:<28} -> {safe_next(target)}")
```

It prints:

```text
'/bookings?day=2'            -> /bookings?day=2
'https://clinlc.example/'    -> /
'//clinlc.example/'          -> /
'bookings'                   -> /
''                           -> /
```

The third one is a trap: an address that begins with `//` means "another site, with the same scheme".

## Technical example

A small limit that you can test without waiting. The clock comes from outside, as you did with the scanner:

```python
class Limit:
    """At most `most` attempts in `seconds` for each key."""
    def __init__(self, most, seconds, clock):
        self.most, self.seconds, self.clock, self.seen = most, seconds, clock, {}

    def allowed(self, key):
        now = self.clock()
        recent = [t for t in self.seen.get(key, []) if now - t < self.seconds]
        if len(recent) < self.most:
            recent.append(now)
            self.seen[key] = recent
            return True
        self.seen[key] = recent
        return False

time = 0
limit = Limit(3, 60, lambda: time)
print([limit.allowed("ngozi") for _ in range(5)], "and somebody else:", limit.allowed("chuka"))
time = 61
print("one minute later:", limit.allowed("ngozi"))
```

It prints:

```text
[True, True, True, False, False] and somebody else: True
one minute later: True
```

*What if the site runs in four copies?* Then each copy counts for itself, and the attacker has four times as many attempts. Count in one shared place, such as the database.

*What if `seen` grows for ever?* An attacker with a million invented names fills your memory. Your protection has become a new weakness. Remove old entries.

## Real-life scenario

A cooperative with 900 members has a website. The login is excellent. For a forgotten password, the site asks: "What is your mother's first name?"

A dismissed employee knows most of the members. He knows most of their mothers.

*Which door did he use?* The window. The strong password of the chairwoman did not matter for one second.

*What if the site had sent a link by email instead?* Then he would have needed her mailbox. The security of all accounts is now the security of the mailbox. This is much better, and everybody should know it. Protect your email with a second factor first of all.

*What if the link had been `/reset?user=chairwoman`?* Some systems really do this. It is a link that everybody can write.

*What if the site had written to her: "Your password was changed. Was it you?"* She would have known it at 9:02 and not three weeks later. Such messages cost nothing, and they are among the best protections that exist.

*And how do we help the members without email?* In the office, with an identity card, and two employees. A slow way is allowed to exist. It only has to be as careful as the fast one.

## Common mistakes

- Secret questions.
- A reset link that works twice, or for ever, or contains the user's name.
- "This email address is not registered."
- A limit for the login, and none for the reset code.
- Counting in a cookie or in the session.
- A CSRF check that accepts two empty values.
- Deleting with a link.
- Not telling the user that something important has changed.

## Check yourself

1. Why is the reset link stored as a hash, and why is a fast hash enough?
2. Explain CSRF to somebody with the example of a signed blank cheque.
3. Why can the page with the cats not simply read the secret from your form?
4. You count failed logins per name. How can someone misuse this?
5. What is wrong with `/login?next=//example.org`?

## Sources

Composed from the OWASP cheat sheets on forgotten passwords and on cross-site request forgery prevention, the Python documentation (`secrets`, `hmac`), and Tom Scott's Computerphile video on forged requests. The cooperative is invented.

**Legal practice:** the *Web Security Academy* has laboratories about authentication and CSRF, linked below this lesson.

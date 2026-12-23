---
id: c06
title: Files, settings and other people's code
minutes: 55
---

## Concept

Your own code can be perfect, and the site can still be open. Three things live *around* the code, and they are often forgotten, because nobody "wrote" them:

- **Files** that visitors upload. A file is a very large value from a stranger.
- **Settings**: what is switched on, what is visible, what is said when something breaks.
- **Other people's code**: Flask, and the packages that Flask uses, and the packages that these use. You have written perhaps 300 lines. You are running perhaps 200,000.

## Deep dive

### Files

A patient uploads a photo of her insurance card. What did she choose? *Everything*: the name, the type, the size and the content. Here is what the browser says about it, and what is really in it:

```python
import io
from flask import Flask, request

app = Flask(__name__)

@app.post("/upload")
def upload():
    f = request.files["card"]
    return {"name": f.filename, "type it claims": f.mimetype, "first bytes": f.stream.read(8).hex(" ")}

page = b"<h1>I am not a picture</h1>"
answer = app.test_client().post("/upload", data={"card": (io.BytesIO(page), "../../card.png", "image/png")})
print(answer.json)
```

It prints:

```text
{'first bytes': '3c 68 31 3e 49 20 61 6d', 'name': '../../card.png', 'type it claims': 'image/png'}
```

It says `image/png`, and the first bytes are `3c 68 31`, which is `<h1`. The type is only a claim. And the name contains `../..`, which means "two folders up". If you save the file under this name, the visitor decides *where* it is saved.

Six rules, and none of them is difficult:

1. **Your own name.** `secrets.token_hex(16)`, and an ending that *you* choose. The original name can be stored in the database, as a text to show.
2. **Look inside.** Real pictures begin with fixed bytes. PNG: `89 50 4e 47 0d 0a 1a 0a`. JPEG: `ff d8 ff`. PDF: `%PDF-`. This keeps out mistakes and simple tricks. For more certainty, open the picture with a library and save it again.
3. **A limit for the size**, before you read it. In Flask: `MAX_CONTENT_LENGTH`.
4. **Not in a folder that the web server serves.** Send it through a function that asks: who are you, and may you see this?
5. **`X-Content-Type-Options: nosniff`** when you send it. Otherwise, the browser may guess a type by itself.
6. **An owner**, as with every record. An uploaded insurance card is a patient file.

If a file name from outside must really be used, check where it leads *after* resolving it:

```python
from pathlib import Path

FOLDER = Path("/srv/uploads")

def inside(name):
    path = (FOLDER / name).resolve()
    return path.is_relative_to(FOLDER)

for name in ["card.png", "2027/card.png", "../settings.py", "/etc/hostname"]:
    print(f"{name:<16} {inside(name)}")
```

It prints:

```text
card.png         True
2027/card.png    True
../settings.py   False
/etc/hostname    False
```

The last one surprises many: if you join a folder with an *absolute* path, the folder disappears.

### Settings

**What does your site say when it breaks?** For visitors: one friendly sentence, and a number. For you: everything, in a log. A page full of technical details tells a stranger which programs you use, in which folders, and sometimes with which password.

```python
from flask import Flask

app = Flask(__name__)
app.logger.disabled = True                                  # Flask's own long message, not needed in this example

@app.errorhandler(500)
def broken(problem):
    number = "A1B2C3"                                       # in a real site: secrets.token_hex(3)
    print("LOG: ", number, repr(problem.original_exception))  # in a real site: app.logger.error(...)
    return f"Something went wrong. If you call us, please say {number}.", 500

@app.get("/")
def home():
    return 1 / 0

print("PAGE:", app.test_client().get("/").text)
```

It prints:

```text
LOG:  A1B2C3 ZeroDivisionError('division by zero')
PAGE: Something went wrong. If you call us, please say A1B2C3.
```

**Debug mode** is a workshop with the door open. It shows the code and allows commands. It is for your own computer, and nowhere else.

**A list for the last check before a site goes live:**

- Debug is off, and there is a real server, not `flask run`.
- HTTPS, and cookies with `Secure`, `HttpOnly` and `SameSite`.
- The headers: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`.
- No default passwords. No test accounts. No pages that nobody needs.
- Secrets come from outside, and are different in the test system and in the real one.
- Files such as `.git`, `.env` and `backup.zip` cannot be reached.
- Somebody receives the log, and knows what to do with it.

### Other people's code

You trust every package that you install, and everybody who can change it. Four habits help:

1. **Fewer.** Do you need a package to make text blue?
2. **Exact versions**, in `requirements.txt`: `flask==3.1.3`. Then you know what is running, and tomorrow it is the same.
3. **Look for known weaknesses**, automatically. `pip-audit` compares your list with a public database. GitHub's Dependabot does the same, and even proposes the repair.
4. **Read the name twice.** People publish packages with *almost* the right name, and wait for typing mistakes.

```python
def unpinned(requirements):
    result = []
    for line in requirements.splitlines():
        line = line.split("#")[0].strip()
        if line and "==" not in line:
            result.append(line)
    return result

print(unpinned("flask==3.1.3\nrequests\npillow>=10   # for the pictures\n\npytest==8.4.1"))
```

It prints:

```text
['requests', 'pillow>=10']
```

*Exact versions alone make you old.* A list that nobody touches for three years is exactly known, and full of holes. The two habits belong together: fix the version, and look every week.

## Technical example

Settings can be tested like everything else. Then nobody can switch them off by accident:

```python
from flask import Flask

def create_app():
    app = Flask(__name__)
    app.config.update(SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=2_000_000)

    @app.after_request
    def headers(answer):
        answer.headers.setdefault("Content-Security-Policy", "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        answer.headers["X-Content-Type-Options"] = "nosniff"
        answer.headers["Referrer-Policy"] = "same-origin"
        return answer

    @app.get("/")
    def home(): return "hello"
    return app

app = create_app()
NEEDED = ["Content-Security-Policy", "X-Content-Type-Options", "Referrer-Policy"]
for address in ["/", "/does-not-exist"]:
    answer = app.test_client().get(address)
    print(address, answer.status_code, "missing:", [h for h in NEEDED if h not in answer.headers])
print("debug is off:", not app.debug, "| size limit:", app.config["MAX_CONTENT_LENGTH"])
```

It prints:

```text
/ 200 missing: []
/does-not-exist 404 missing: []
debug is off: True | size limit: 2000000
```

The second address is important. Error pages are pages too, and they are the ones that people forget.

*What if you set `SESSION_COOKIE_SECURE` and test on `http://`?* Then the browser does not send the cookie, and you cannot sign in. This is correct, and has cost many people an afternoon. Take the value from the environment: on for the real site, off on your own computer.

## Real-life scenario

A job agency lets people upload their CV. The site saves it as `uploads/<name of the file>`, in a folder that everybody can open. It works for years.

*First accident.* Two people upload `CV.pdf` on the same day. The second replaces the first. A nurse gets an interview as a bricklayer.

*Second accident.* A search engine finds the folder. 11,000 CVs, with addresses, telephone numbers and dates of birth, are in the search results. Nobody attacked anything.

*What if every file had its own random name?* No first accident. For the second, it helps only a little: if the folder shows its list, the names are not secret.

*What if the files had gone through a function with an owner check?* No second accident.

*How did they find out?* A candidate searched for her own name. Not the agency, not the log, not the expensive firewall.

*Which of the six rules was the cheapest?* All six together are about 25 lines. You will write them in E08.

## Common mistakes

- Trusting the file name, the ending or the type.
- "We only allow `.png`", and checking only the name.
- Uploads in the public folder.
- Debug mode "only for today".
- The details of an error on the page. Or the opposite: nowhere at all.
- Headers on all pages, except the error pages.
- Installing a package from the first search result.
- No one responsible for updates.

## Check yourself

1. Which four things about an uploaded file does the visitor decide?
2. Why do you look at the first bytes, and why is this not a complete protection?
3. What does a visitor see when the site breaks, and what do you see?
4. "We fixed all versions, so we are safe." What is missing?
5. Why should a test ask for a page that does not exist?

## Sources

Composed from the OWASP cheat sheets on file uploads, error handling and vulnerable dependencies, the documentation of Flask (`MAX_CONTENT_LENGTH`, security considerations) and Python (`pathlib`). The job agency is invented.

**Legal practice:** the *Web Security Academy* has laboratories about file uploads and information disclosure, linked below this lesson.

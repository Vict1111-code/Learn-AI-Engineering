---
id: c04
title: Pages and forms with Flask
minutes: 60
---

## Concept

**Flask** is a Python tool for making websites. It takes care of the sockets, reads the HTTP, and calls *your* function for each address. You only say which function belongs to which address.

```python
from flask import Flask

app = Flask(__name__)

@app.get("/")
def home():
    return "Welcome to Hope Clinic"

answer = app.test_client().get("/")
print(answer.status_code, answer.text)
```

It prints:

```text
200 Welcome to Hope Clinic
```

`@app.get("/")` means: when somebody asks for the address `/`, run the function below and send back what it returns. An address with its function is called a **route**.

`app.test_client()` is a pretend browser. It lets you use the website from Python without opening a port. You will use it in your tests, and it is why this example works on this page.

**GET and POST.** These are the two ways in which a browser asks:

- **GET**: "Please *show* me something." It must not change anything.
- **POST**: "Here is something. Please *do* something with it."

## Deep dive

**A form.** In HTML, a form has fields, and each field has a `name`. When the visitor presses the button, the browser sends the names and what was typed.

```python
from flask import Flask, render_template_string, request

app = Flask(__name__)

PAGE = """
<form method="post">
  <label>Your name <input name="name"></label>
  <button>Send</button>
</form>
{% if name %}<p>Hello, {{ name }}!</p>{% endif %}
"""

@app.route("/", methods=["GET", "POST"])
def hello():
    name = request.form.get("name", "").strip()
    return render_template_string(PAGE, name=name)

browser = app.test_client()
print("Hello" in browser.get("/").text)
print("Hello, Ada!" in browser.post("/", data={"name": "Ada"}).text)
```

It prints:

```text
False
True
```

`PAGE` is a **template**: HTML with holes. `{{ name }}` is a hole for a value, and `{% if %}` is a decision. In a real project, templates are files in a folder called `templates`, and you write `render_template("hello.html", name=name)`.

`request.form.get("name", "")` reads a field safely. With `request.form["name"]`, a request without this field gives an error page.

**The most important idea in this lesson.** What the visitor typed goes into a page of HTML. What if he types HTML?

```python
from flask import Flask, render_template_string

app = Flask(__name__)
typed = "<script>alert('hi')</script>"

@app.get("/unsafe")
def unsafe():
    return f"<p>Hello, {typed}!</p>"

@app.get("/safe")
def safe():
    return render_template_string("<p>Hello, {{ name }}!</p>", name=typed)

browser = app.test_client()
print(browser.get("/unsafe").text)
print(browser.get("/safe").text)
```

It prints:

```text
<p>Hello, <script>alert('hi')</script>!</p>
<p>Hello, &lt;script&gt;alert(&#39;hi&#39;)&lt;/script&gt;!</p>
```

In the first page, the browser sees a real `<script>` and **runs it**. The visitor's text has become part of your program. This is called **cross-site scripting**, or XSS. In the second page, `<` became `&lt;`, which means "show the character `<`". The browser shows the text, exactly as it was typed, and runs nothing. This is called **escaping**.

Templates in Flask do this for you, as long as you follow three rules:

1. Put values into the template through `{{ }}`. Never build HTML with f-strings or `+`.
2. Always put quotes around attributes: `<input value="{{ name }}">`. Without the quotes, escaping is not enough.
3. Never write `{{ name | safe }}` or `Markup(name)` for something that a visitor typed. They switch the protection *off*.

**And never build the template itself from what a visitor typed.** Look closely at the difference:

```python
from flask import Flask, render_template_string

app = Flask(__name__)
typed = "{{ 7 * 7 }}"

with app.app_context():
    print(render_template_string("Hello, " + typed))
    print(render_template_string("Hello, {{ name }}", name=typed))
```

It prints:

```text
Hello, 49
Hello, {{ 7 * 7 }}
```

In the first line, the visitor's text became *code*, and the server calculated it. Today it is 7 × 7. Tomorrow it is your secret key. In the second line it stays data. You will see this pattern again and again, in templates, in SQL, on the command line and in AI prompts: **keep code and data apart.**

**Check on the server.** `<input required maxlength="20">` helps honest visitors. It stops nobody else, as you saw when you wrote HTTP by hand. Check the length, the type and the allowed values again in Python.

**After a POST, redirect.** If you answer a POST with a page and the visitor presses "reload", the browser sends the form a second time: two orders, two payments. Answer with a redirect, and the browser fetches the next page with GET:

```python
from flask import Flask, redirect, request

app = Flask(__name__)
visits = []

@app.post("/visits")
def add():
    reason = request.form.get("reason", "").strip()
    if not 1 <= len(reason) <= 200:
        return "Please give a reason of up to 200 characters.", 400
    visits.append(reason)
    return redirect("/thanks")

browser = app.test_client()
answer = browser.post("/visits", data={"reason": "fever"})
print(answer.status_code, answer.headers["Location"], visits)
print(browser.post("/visits", data={}).status_code, visits)
```

It prints:

```text
302 /thanks ['fever']
400 ['fever']
```

**Starting it for real.** In your terminal, with your code in `app.py`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install flask
flask run
```

It listens on `http://127.0.0.1:5000`. While you develop, `flask run --debug` restarts by itself when you save. **Never use `--debug` where others can reach it.** The debug page can run any Python code that somebody types into it. And `flask run` is for development only. For real visitors there are stronger servers, which the Flask documentation lists.

## Technical example

A page with a name in the address, a form and a clear refusal. Notice what comes from the visitor, and where it is checked:

```python
from flask import Flask, abort, render_template_string

app = Flask(__name__)
DOCTORS = {"eze": "Dr. Eze, Monday to Wednesday", "bako": "Dr. Bako, Thursday and Friday"}

@app.get("/doctors/<name>")
def doctor(name):
    if name not in DOCTORS:
        abort(404)
    return render_template_string("<h1>{{ text }}</h1>", text=DOCTORS[name])

browser = app.test_client()
print(browser.get("/doctors/eze").text)
print(browser.get("/doctors/nobody").status_code)
print(browser.post("/doctors/eze").status_code)
```

It prints:

```text
<h1>Dr. Eze, Monday to Wednesday</h1>
404
405
```

`<name>` in the route catches a piece of the address. The visitor can write anything there, so we look it up in a list of what is *allowed*. The last answer, 405, means "this address exists, but not with POST". Flask refuses by default whatever you did not open.

## Real-life scenario

A church has a website where members can leave prayer requests, and everybody can read them. The young man who built it made the page with an f-string.

One evening somebody writes a "request" that contains a small script. It is invisible. From then on, every member who opens the page runs that script in their own browser, *as if the church's website had written it*. It shows a very real-looking box: "Your session has ended. Please enter your password again." It sends what they type to a stranger.

*What if they look at the address, as you taught them?* It is the right address, with a padlock. The page really comes from the church. The advice does not help here, because the attack comes from inside.

*What if he had used a template?* The page would show a strange-looking text: `<script>...`. Everybody would laugh, somebody would delete it, and that would be all. One habit decides between a joke and a theft.

*What if he tries to repair it by forbidding the word "script"?* Attackers know a hundred ways without that word. Do not search for bad input. **Make every input harmless at the moment you show it.** You will attack exactly this in Module 5, on your own website.

## Common mistakes

- HTML with f-strings.
- `methods=["GET", "POST"]` forgotten, and then 405 for the form.
- A link or a GET that deletes something. Search engines follow links.
- Attributes without quotes.
- Relying on `required` or `maxlength` in the page.
- `--debug` on anything that others can reach.

## Check yourself

1. What is the difference between GET and POST? Which one for "delete this note", and why?
2. Why is the first page in the escaping example dangerous and the second not?
3. What do the three rules for templates prevent?
4. Why should a POST end with a redirect?
5. A visitor sends a form without the field `name`. What happens with `request.form["name"]`, and what with `.get("name", "")`?

## Sources

Composed from the Flask documentation (quickstart, security considerations, debugging, deploying to production), MDN's guides to HTML forms and HTTP methods, and OWASP's cross-site scripting prevention cheat sheet.

---
id: c03
title: When data becomes a page
minutes: 55
---

## Concept

A web page is a text. Some parts of this text are *content*, and other parts are *instructions* for the browser: make this bold, load this picture, run this script. The browser cannot know who wrote which part. **For the browser, everything that comes from your site was written by you.**

If a visitor can get instructions into your page, they run in the browser of *everybody who opens it*, with the rights of that person. This is called **cross-site scripting**, or **XSS**. The name is old and not very helpful. Think of it as "a stranger can write on my official paper, above my signature".

What could go wrong? The script can read everything that the victim can read on your site, and press every button that the victim can press. It does not need the victim's password, because the victim is already signed in.

It is injection again (lesson 2). The sink is the page. And again, the repair is to keep content and instructions apart.

## Deep dive

**Escaping** changes the few signs that begin an instruction into harmless ones. `<` becomes `&lt;`. The browser *shows* `<`, and does not *obey* it. Flask's templates do this by themselves for files that end in `.html`, and for `render_template_string`:

```python
from flask import Flask, render_template_string

app = Flask(__name__)
name = "<b>Ada</b>"

with app.app_context():
    print("template: ", render_template_string("<p>Hello {{ name }}</p>", name=name))
    print("safe:     ", render_template_string("<p>Hello {{ name | safe }}</p>", name=name))
print("f-string: ", f"<p>Hello {name}</p>")
```

It prints:

```text
template:  <p>Hello &lt;b&gt;Ada&lt;/b&gt;</p>
safe:      <p>Hello <b>Ada</b></p>
f-string:  <p>Hello <b>Ada</b></p>
```

In the second and third line, Ada has become bold. It is a harmless marker, and it proves everything: this value can write instructions. **`| safe` does not make anything safe.** It is a promise from *you* to the template: "I guarantee that this is harmless." When you review code, search for `safe`, `Markup(`, `autoescape false` and for HTML in f-strings. At each one, ask: who wrote this value?

**The same sign is not dangerous everywhere.** A page has different *places*, and each has its own rules:

| Place | Example | What protects it |
| --- | --- | --- |
| Between tags | `<p>{{ x }}</p>` | escaping, automatically |
| In an attribute | `<input value="{{ x }}">` | escaping **and the quotes** |
| A link | `<a href="{{ x }}">` | escaping is *not enough*: check the scheme |
| Inside a script | `<script>let x = {{ x \| tojson }}</script>` | `tojson`, never the plain value |
| A style, or the name of a tag | | do not put strangers' values there at all |

**Attributes without quotes.** In `<input value={{ x }}>`, a space ends the value. What comes after it is a new attribute. The template cannot protect you, because a space is not a special sign. Always write the quotes.

**Links.** An address begins with a scheme: `https:`, `mailto:`, and some that do not open a page but *run* something. A profile field "my website" may therefore only accept the schemes that you expect:

```python
from urllib.parse import urlsplit

def good_link(text):
    parts = urlsplit(text.strip())
    return parts.scheme in ("http", "https") and parts.netloc != ""

for link in ["https://clinic.example/ada", "HTTP://clinic.example", "clinic.example", "mailto:ada@clinic.example", "file:///C:/notes.txt", ""]:
    print(f"{link!r:<32} {good_link(link)}")
```

It prints:

```text
'https://clinic.example/ada'     True
'HTTP://clinic.example'          True
'clinic.example'                 False
'mailto:ada@clinic.example'      False
'file:///C:/notes.txt'           False
''                               False
```

It is an allow-list again. We do not list the bad schemes, because we do not know them all. We list the two good ones.

**Data for your own script.** Your page needs the patient's name in JavaScript. `tojson` writes it so that it can end neither the text nor the `<script>`:

```python
from flask import Flask, render_template_string

app = Flask(__name__)
with app.app_context():
    print(render_template_string("<script>const patient = {{ name | tojson }};</script>", name='Ada "Queen" </b> Obi'))
```

It prints:

```text
<script>const patient = "Ada \"Queen\" \u003c/b\u003e Obi";</script>
```

**The second wall: tell the browser what you never do.** Even careful people make mistakes. The header `Content-Security-Policy`, or **CSP**, tells the browser which sources of scripts are allowed. If your site needs no script inside its pages, say so, and an injected one will not run:

```text
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'
```

In words: load everything only from my own site, no scripts written inside a page, no plugins, and nobody may put my page into a frame. The last part also protects against a trick where your page lies invisibly under another one, and the visitor clicks on your button without knowing it.

CSP is a safety belt. It is not a reason to drive without looking.

**And the cookie?** `HttpOnly`, from Module 3, means that scripts cannot read the session cookie. This is good, and it is not enough: a script on your page does not need the cookie. It can act directly.

## Technical example

How do you test a whole page? Not by searching for one text, but by reading the page *the way a browser does*, and asking: did the visitor's value create anything new?

```python
from html.parser import HTMLParser
from flask import Flask, render_template_string

MARKER = 'x"><i class=marker>hello</i>'

class Reader(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.created, self.text = [], ""
        self.feed(html)
    def handle_starttag(self, tag, attributes):
        if ("class", "marker") in attributes:
            self.created.append(tag)
    def handle_data(self, data):
        self.text += data

app = Flask(__name__)
pages = {
    "good":   '<p>{{ x }}</p><input value="{{ x }}">',
    "a safe": '<p>{{ x | safe }}</p>',
    "f-text": f'<input value="{MARKER}">',
}
with app.app_context():
    for name, template in pages.items():
        page = Reader(render_template_string(template, x=MARKER))
        print(f"{name:<7} new tags: {page.created}")
```

It prints:

```text
good    new tags: []
a safe  new tags: ['i']
f-text  new tags: ['i']
```

The marker is a slanted word, nothing more. If an `<i>` appears in the page's structure, the value has escaped from its place. Use one such marker for every field of your site, and one test protects all pages.

*What if you only check that `<script>` is not in the page?* Then a page that lets every other tag through is green.

*What if the value is saved today and shown next week, on a page for the manager?* That is the most dangerous kind, because the victim does nothing unusual. So test *every* page on which a value appears, and not only the one where it is typed.

## Real-life scenario

A market has a website where sellers describe their goods. One seller discovers that `<b>` makes his text bold, and it looks better. Soon, everybody does it. The owner sees it and is happy: "How clever my sellers are!"

Her nephew is not happy. "If they can write bold," he says, "they can write anything that a browser understands."

*What if she ignores him?* The next seller is not a seller. Everybody who looks at his goods runs his instructions, also the owner, who is signed in as the administrator.

*What if the nephew simply forbids `<b>`?* Then the sellers write `<strong>`. And the real problem stays.

*What do they do?* Everything is escaped. For bold text, sellers can write `*fresh fish*`. The program first escapes the whole text, and *then* turns the stars into `<b>`. The instructions are now made by the site and not by the visitor. If they need more, they take a well-known library that cleans HTML with an allow-list. They do not write one.

*And the old descriptions?* They are in the database, with their tags. Because the protection is at the *sink*, they are harmless from the first minute.

## Common mistakes

- `| safe`, "because otherwise the page shows strange signs". The strange signs were the protection.
- HTML built with f-strings, "only for this small error message". Error messages repeat what the visitor typed.
- Attributes without quotes.
- Checking a link with `startswith("http")`. (`httpanything:` begins with it too.)
- Cleaning when saving, and not when showing.
- CSP with `'unsafe-inline'` for scripts. Then the belt is not closed.
- Believing that only `<script>` is dangerous.

## Check yourself

1. Why does the browser not see who wrote which part of the page?
2. A colleague uses `| safe` on the clinic's own opening hours, which only the manager can edit. Is it a problem?
3. Which place in a page is protected neither by escaping nor by quotes?
4. What does `script-src 'self'` do, and why is it only the second wall?
5. Why must you test the page where a value is *shown*, and not where it is typed?

## Sources

Composed from the OWASP cheat sheets on cross-site scripting prevention and Content Security Policy, the documentation of Flask and Jinja, and Tom Scott's Computerphile video on cross-site scripting.

**Legal practice:** the *Web Security Academy* has laboratories for this weakness, linked below this lesson. After each one, come back and ask: which line in the table above was missing?

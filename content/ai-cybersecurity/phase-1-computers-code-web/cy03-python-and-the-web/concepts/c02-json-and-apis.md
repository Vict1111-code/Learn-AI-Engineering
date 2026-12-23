---
id: c02
title: JSON and web APIs
minutes: 45
---

## Concept

People read web pages. Programs do not want pages with colours and menus. They want only the facts. So many websites have a second door for programs, called an **API**. You ask with the same HTTP that you learned in Module 1, and you get data back, usually in a format called **JSON**.

```text
GET /stock/gloves HTTP/1.1
Host: pharmacy.example

HTTP/1.1 200 OK
Content-Type: application/json

{"item": "gloves", "boxes": 12, "ordered": false}
```

JSON is only text, and it looks almost like a Python dictionary. One line turns it into a real one:

```python
import json

text = '{"item": "gloves", "boxes": 12, "ordered": false}'
data = json.loads(text)
print(data["item"], data["boxes"] + 1)
print(type(data))
```

It prints:

```text
gloves 13
<class 'dict'>
```

`json.loads` reads text into Python. `json.dumps` turns Python into text. The `s` means "string". Without the `s`, `json.load` and `json.dump` work with files.

## Deep dive

**What JSON can hold.** Six things, and nothing else:

| JSON | Python |
| --- | --- |
| `{"a": 1}` | dictionary |
| `[1, 2]` | list |
| `"text"` | text, always in double quotes |
| `12`, `7.5` | number |
| `true`, `false` | `True`, `False` |
| `null` | `None` |

There are no dates. People write them as text, and you have to know the format.

**Data inside data.** Real answers have lists in dictionaries in lists. Go in one step at a time:

```python
import json

text = """
{"clinic": "Hope", "staff": [
    {"name": "Ngozi", "shifts": ["Mon", "Tue"]},
    {"name": "Chuka", "shifts": []}
]}
"""
data = json.loads(text)
print(data["staff"][0]["name"])
for person in data["staff"]:
    print(person["name"], len(person["shifts"]))
```

It prints:

```text
Ngozi
Ngozi 2
Chuka 0
```

When you are lost, print it neatly: `print(json.dumps(data, indent=2))`.

**Asking for data from Python.** The standard library can do it:

```python
# Needs the internet. Run it in your real terminal, not on this page.
import json
from urllib.request import urlopen

with urlopen("https://api.github.com/repos/python/cpython", timeout=10) as answer:
    data = json.load(answer)
print(data["full_name"], data["stargazers_count"])
```

Two things to notice. `timeout=10` says how many seconds you are willing to wait. Without it, a dead server can hold your program for ever. And you did not need a password, because this data is public. Many APIs want a **key**: a long secret text that says who you are. Treat it like a password. It never goes into the code or into Git.

**Status codes are part of the answer.** `200` is fine, `401` means "who are you?", `403` "you may not", `404` "there is no such thing", `429` "you ask too often", and `500` "we have a problem". `urlopen` raises an `HTTPError` for the bad ones.

**Never trust data because it is tidy.** JSON from somebody else can be broken, can have missing fields, and can contain the wrong type. Somebody may have written it on purpose. Three checks:

1. Can it be read at all? `json.loads` raises `json.JSONDecodeError`.
2. Is the field there? Use `.get("field")`, or check with `in`.
3. Is it the type that you expect? `isinstance(x, int)`.

```python
import json

def boxes_in(text):
    """The number of boxes, or None if the answer makes no sense."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    boxes = data.get("boxes")
    if type(boxes) is not int or boxes < 0:
        return None
    return boxes

print(boxes_in('{"boxes": 12}'))
print(boxes_in('{"boxes": "12"}'), boxes_in('{"boxes": -4}'), boxes_in('[]'), boxes_in('<html>Error</html>'))
```

It prints:

```text
12
None None None None
```

The last one happens all the time in real life. The server has a problem and sends an error *page*, and your program tries to read it as data.

(Why `type(boxes) is not int` and not `isinstance`? Because in Python `True` also counts as an `int`, and "true boxes of gloves" is nonsense.)

## Technical example

A pharmacy sends its stock as JSON every morning. The clinic wants to know what to order. We read it, keep only what matters, and save three fields to a new file:

```python
import json

answer = """[
  {"item": "gloves", "boxes": 2, "minimum": 10, "shelf": "A1"},
  {"item": "masks", "boxes": 40, "minimum": 20, "shelf": "A2"},
  {"item": "syringes", "minimum": 5}
]"""

orders, problems = [], 0
for row in json.loads(answer):
    if "boxes" not in row or "minimum" not in row:
        problems += 1
        continue
    if row["boxes"] < row["minimum"]:
        orders.append({"item": row["item"], "have": row["boxes"], "order": row["minimum"] - row["boxes"]})

with open("orders.json", "w") as f:
    json.dump(orders, f, indent=2)

print(open("orders.json").read())
print("rows I could not use:", problems)
```

It prints:

```text
[
  {
    "item": "gloves",
    "have": 2,
    "order": 8
  }
]
rows I could not use: 1
```

The syringes have no number of boxes. We do not guess "zero", and we do not stay silent. We count the problem and say so, exactly as with the log lines in Module 2.

## Real-life scenario

A bus company has an app that shows where the buses are. The app asks the company's API: `GET /api/trips/8841`. A student looks at the traffic between the app and the server, which she may do on her own phone, and sees the answer:

```text
{"trip": 8841, "bus": "Red 4", "arrives": "08:12",
 "driver": {"name": "M. Adeyemi", "phone": "0803...", "home": "14 Oke Road"}}
```

The app shows only the bus and the time. But the server sends the driver's phone number and home address to *everybody who asks*.

*What if the developer says "but we do not show it"?* The screen is not the border. **The API is.** Whatever the server sends has been given away, whether or not somebody paints it on a screen.

*What if she asks for `/api/trips/8842`, `8843`, `8844`…?* She can collect the address of every driver in one night. She does not do that. She tells the company, and stops. Looking at what your own app receives is one thing. Collecting other people's data is another, and in most countries it is a crime.

*What if the server had sent only what the app needs?* Then there would be nothing to find. The rule is: **choose the fields that go out, one by one.** Never send the whole row and hope that the other side ignores the rest.

## Common mistakes

- Using single quotes in JSON: `{'a': 1}` is Python and not JSON.
- `data["field"]` for a field that is sometimes missing.
- No `timeout`.
- Believing that whatever the app does not show is secret.
- Writing an API key into the code.
- Asking in a loop, a thousand times a second. The server blocks you, and rightly.

## Check yourself

1. What is the difference between `json.load` and `json.loads`?
2. Which Python value does JSON `null` become?
3. Your program stops with `JSONDecodeError`, although the address is right. What did the server probably send?
4. Why is it dangerous to send the whole database row to an app?
5. Write down three checks that you would do before using a number from someone else's API.

## Sources

Composed from the official Python documentation (`json`, `urllib.request`), MDN's guides to JSON and HTTP status codes, and the OWASP API Security Top 10 (object property level authorization).

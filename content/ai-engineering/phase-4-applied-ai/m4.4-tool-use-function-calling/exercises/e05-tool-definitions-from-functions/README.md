# E05. Write the function once, get the tool definition for free

**Scenario.** A pharmacy chain in Dar es Salaam has twelve tools for its assistant, and each one is written twice: once as a Python function and once, by hand, as a JSON schema for the model. The two drift apart. Last week the function gained an argument `branch_id` that the schema never mentioned, so the model could not use it. Lesson 2 says a tool is read by a model that cannot ask questions, so the definition must be complete and exact. You generate the definition **from** the function, its type hints and its docstring, and refuse functions that would make a bad tool. Then you write the helper that keeps big results small, because a tool result is read by the model too.

Only the Python standard library is needed (`inspect`, `typing`, `re`).

**Task.**

- `tool_from_function(fn)` returns `{"name", "description", "parameters"}`:
  - `name` is `fn.__name__`. It must match `^[a-z][a-z0-9_]{0,63}$`, otherwise raise `ValueError`.
  - `description` is the docstring's first paragraph (the text before the first blank line), with its lines joined by single spaces. A missing docstring, or a description shorter than 20 characters, raises `ValueError`: a tool without a real description is a guess for the model.
  - `parameters` is a JSON schema object: `{"type": "object", "properties": {...}, "required": [...], "additionalProperties": False}`.
  - Each argument needs a type hint (otherwise `ValueError`): `str` → `"string"`, `int` → `"integer"`, `float` → `"number"`, `bool` → `"boolean"`, `list[str]` → `{"type": "array", "items": {"type": "string"}}`, and `Literal["a", "b"]` → `{"type": "string", "enum": ["a", "b"]}`. Any other hint raises `ValueError`.
  - If the docstring has a line `name: text` for an argument (after the first paragraph, any indentation), that text becomes the property's `"description"`.
  - Arguments without a default are `required`, in the order of the signature. An argument with a default gets `"default"` in its property.
- `page_result(rows, page=1, page_size=20, fields=None)` returns `{"items", "total", "page", "note"}`:
  - `items` are the rows of that page (pages start at 1), each reduced to `fields` (in that order) when `fields` is given.
  - `note` is `"showing A-B of T"` (1-based, inclusive) and, when more rows follow, `"; ask with page=N"` with the next page. With no rows on the page, the note is `"no results on page P of T"`.
  - `page` below 1 or `page_size` below 1 raises `ValueError`.

**Why this is a piece of the project.** The project's shop assistant has several tools. Generate every definition with this function and add a test that fails when a tool has no description, so a teammate cannot add a tool the model cannot read.

**What if** a search tool returned all 312 matching products? The result would push the customer's actual question out of the model's attention and cost more than the rest of the chat. A page with a note ("showing 1-20 of 312; ask with page=2") gives the model what it needs and tells it, honestly, that there is more.
